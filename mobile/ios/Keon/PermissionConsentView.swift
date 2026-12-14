import Foundation
import SwiftUI

private struct ChatMessage: Codable {
    let role: String
    let content: String
}

private struct ChatRequest: Encodable {
    let messages: [ChatMessage]
}

private struct ChatResponse: Decodable {
    let reply: String
}

private struct ChatError: Decodable {
    let detail: String
}

struct PermissionConsentView: View {
    @State private var serverURL = ""
    @State private var apiToken = ""
    @State private var prompt = ""
    @State private var response = "HTTPS DemoPHO API adresini girerek sohbeti başlat."
    @State private var messages: [ChatMessage] = []
    @State private var isSending = false

    var body: some View {
        NavigationStack {
            VStack(spacing: 16) {
                Text("KeonXAI • DemoPHO")
                    .font(.title.bold())

                Text("""
                HTTPS DemoPHO API adresini gir. AI sağlayıcı anahtarı sunucu yapılandırmasında saklanır.
                Windows, Linux, Android ve iOS için yazılım taslağı/kod önerisi alabilirsin.
                Üretilen kod otomatik çalıştırılmaz veya cihazlara yüklenmez.
                """)
                .multilineTextAlignment(.leading)

                TextField("https://sunucu-adresi", text: $serverURL)
                    .textInputAutocapitalization(.never)
                    .keyboardType(.URL)
                    .textFieldStyle(.roundedBorder)
                    .autocorrectionDisabled()

                SecureField("API erişim tokeni (isteğe bağlı)", text: $apiToken)
                    .textFieldStyle(.roundedBorder)

                ScrollView {
                    Text(response)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
                .frame(maxHeight: .infinity)

                TextField("Mesajını yaz", text: $prompt, axis: .vertical)
                    .textFieldStyle(.roundedBorder)
                    .lineLimit(1...4)

                Button(isSending ? "DemoPHO yanıtlıyor…" : "DemoPHO’ya sor") {
                    Task { await sendMessage() }
                }
                .buttonStyle(.borderedProminent)
                .disabled(isSending)
            }
            .padding()
        }
    }

    @MainActor
    private func sendMessage() async {
        let text = prompt.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !text.isEmpty else {
            response = "Bir mesaj yaz."
            return
        }
        guard let base = URL(string: serverURL.trimmingCharacters(in: .whitespacesAndNewlines)),
              base.scheme?.lowercased() == "https",
              base.host != nil else {
            response = "Güvenli bağlantı için geçerli bir HTTPS API adresi gerekli."
            return
        }

        prompt = ""
        messages.append(ChatMessage(role: "user", content: text))
        if messages.count > 30 {
            messages.removeFirst(messages.count - 30)
        }
        let outgoingMessages = messages
        isSending = true
        response = "DemoPHO yanıtlıyor…"
        defer { isSending = false }

        do {
            let endpoint = base.appending(path: "api/v1/chat")
            var request = URLRequest(url: endpoint)
            request.httpMethod = "POST"
            request.timeoutInterval = 60
            request.setValue("application/json", forHTTPHeaderField: "Content-Type")
            let token = apiToken.trimmingCharacters(in: .whitespacesAndNewlines)
            if !token.isEmpty {
                request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
            }
            request.httpBody = try JSONEncoder().encode(ChatRequest(messages: outgoingMessages))

            let (data, urlResponse) = try await URLSession.shared.data(for: request)
            guard let httpResponse = urlResponse as? HTTPURLResponse else {
                throw ChatClientError.invalidResponse
            }
            guard (200...299).contains(httpResponse.statusCode) else {
                let apiError = try? JSONDecoder().decode(ChatError.self, from: data)
                throw ChatClientError.server(
                    apiError?.detail ?? "API isteği başarısız oldu (\(httpResponse.statusCode))."
                )
            }
            let chatResponse = try JSONDecoder().decode(ChatResponse.self, from: data)
            messages.append(ChatMessage(role: "assistant", content: chatResponse.reply))
            self.response = chatResponse.reply
        } catch {
            messages.removeLast()
            response = error.localizedDescription
        }
    }
}

private enum ChatClientError: LocalizedError {
    case invalidResponse
    case server(String)

    var errorDescription: String? {
        switch self {
        case .invalidResponse:
            return "DemoPHO API geçersiz yanıt verdi."
        case .server(let message):
            return message
        }
    }
}
