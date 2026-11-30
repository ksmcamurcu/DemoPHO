package com.keon.ai.x.dark

import android.os.Bundle
import android.view.Gravity
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(48, 48, 48, 48)
            gravity = Gravity.CENTER
        }

        val title = TextView(this).apply {
            text = "KeonXAI • DemoPHO Yapay Zeka"
            textSize = 24f
        }

        val notice = TextView(this).apply {
            text = """
                Bana yazılım, uygulama veya işletim sistemi hakkında ne yapmak istediğini söyle.
                Keon Windows, Linux, Android, iOS ve gelecekteki cihazlar için yapı planı,
                kod taslağı ve test önerisi hazırlayabilir.

                Bu prototip dış AI anahtarı gerektirmez ve kullanıcı kodunu çalıştırmaz,
                cihazlara otomatik yükleme veya dağıtım yapmaz.
            """.trimIndent()
            textSize = 16f
            setPadding(0, 32, 0, 32)
        }

        val chatOutput = TextView(this).apply {
            text = "Merhaba! Keon ile konuşmaya hazırım."
            textSize = 16f
            setPadding(0, 16, 0, 16)
        }

        val chatInput = EditText(this).apply {
            hint = "Örneğin: Android için kamera uygulaması taslağı oluştur"
        }

        val askButton = Button(this).apply {
            text = "Demopho’ya sor"
            setOnClickListener {
                val request = chatInput.text.toString().trim()
                chatOutput.text = if (request.isEmpty()) {
                    "Bir istek yaz."
                } else {
                    demophoReply(request)
                }
            }
        }

        root.addView(title)
        root.addView(notice)
        root.addView(chatOutput)
        root.addView(chatInput)
        root.addView(askButton)
        setContentView(ScrollView(this).apply { addView(root) })
    }

    private fun demophoReply(request: String): String {
        val platforms = listOf("Windows", "Linux", "Android", "iOS")
        val matched = platforms.filter { request.contains(it, ignoreCase = true) }
        val platformText = if (matched.isEmpty()) "çoklu platform" else matched.joinToString(", ")
        val kind = when {
            request.contains("işletim sistemi", ignoreCase = true) -> "işletim sistemi"
            request.contains("uygulama", ignoreCase = true) -> "uygulama"
            request.contains("kod", ignoreCase = true) -> "kod"
            else -> "yazılım"
        }
        return """
            Hedef: $platformText
            Tür: $kind

            1. Gereksinimleri ve hedef cihazları listele.
            2. Hangi kurumsal sınırlar ve izinler gerekli belirle.
            3. Modüler proje yapısı ve test planı oluştur.
            4. Kullanıcı onayıyla dış paketleme ve imzalama için hazırla.

            Bu yerel Demopho prototipi herhangi bir kodu çalıştırmaz,
            cihaza erişmez veya yayımlama yapmaz.
        """.trimIndent()
    }
}
