import SwiftUI

struct PermissionConsentView: View {
    @State private var request = ""
    @State private var response = "Merhaba! KeonXAI ile konuşmaya hazırım."

    var body: some View {
        NavigationStack {
            VStack(spacing: 20) {
                Text("Bana yardım et")
                    .font(.title.bold())

                Text("""
                Windows, Linux, Android, iOS ve gelecekteki cihazlar için yazılım,
                uygulama veya işletim sistemi taslağı hazırlayabilirim.

                Bu prototip dış AI anahtarı gerektirmez, kullanıcı kodunu çalıştırmaz,
                cihaza otomatik yükleme veya dağıtım yapmaz.
                """)
                .multilineTextAlignment(.leading)
                .padding()

                Text(response)
                    .frame(maxWidth: .infinity, alignment: .leading)

                TextField("Örneğin: iOS için not uygulaması taslağı oluştur", text: $request)
                    .textFieldStyle(.roundedBorder)

                Button("Demopho’ya sor") {
                    response = demophoReply(request)
                }
                .buttonStyle(.borderedProminent)
            }
            .padding()
        }
    }

    private func demophoReply(_ request: String) -> String {
        if request.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            return "Bir istek yaz."
        }

        let platforms = ["Windows", "Linux", "Android", "iOS"].filter {
            request.localizedCaseInsensitiveContains($0)
        }
        let platformText = platforms.isEmpty ? "çoklu platform" : platforms.joined(separator: ", ")
        return """
        Hedef: \(platformText)

        1. Gereksinimleri ve hedef cihazları listele.
        2. İzinleri ve güvenlik sınırlarını belirle.
        3. Modüler proje yapısı ve test planı oluştur.
        4. Kullanıcı onayıyla dış paketleme ve imzalama için hazırla.

        Bu prototip kodu çalıştırmaz, cihaza erişmez veya yayımlama yapmaz.
        """
    }
}
