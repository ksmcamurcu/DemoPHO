import SwiftUI

struct PermissionConsentView: View {
    @State private var showConsent = true
    @State private var activated = false

    var body: some View {
        NavigationStack {
            VStack(spacing: 20) {
                Text("Bana yardım et")
                    .font(.title.bold())

                Text("""
                Keon’u etkinleştirmek için yalnızca aşağıdaki erişimleri açıkça seçebilirsiniz:

                • Kullanıcı tarafından seçilen depolama içeriği
                • Kamera ve mikrofon
                • Bildirimler
                • Bluetooth, Wi-Fi ve NFC
                • Ekran görünümü veya kontrolü yalnızca iOS izin ekranıyla

                Keon kendini cihazlara gizlice yükleyemez veya yayamaz.
                Maddi işlemler, teşhis ve gizli veri toplama yapamaz.
                Mesaj veya telefon işlemleri yalnızca iOS paylaşım onayıyla yapılır.
                """)
                .multilineTextAlignment(.leading)
                .padding()

                Button("Bana yardım et") {
                    showConsent = true
                }
                .buttonStyle(.borderedProminent)

                Button("Hayır") {
                    activated = false
                    exit(0)
                }
                .buttonStyle(.bordered)

                if activated {
                    Text("Keon hazır")
                        .foregroundStyle(.green)
                }
            }
            .padding()
            .confirmationDialog(
                "Keon’a açıkça seçtiğiniz yetkileri vermek ve gizlilik bildirimini kabul ediyor musunuz?",
                isPresented: $showConsent,
                titleVisibility: .visible
            ) {
                Button("Evet") {
                    activated = true
                }
                Button("Hayır", role: .cancel) {
                    activated = false
                }
            }
        }
    }
}
