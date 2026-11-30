package ai.demopho.keon

import android.os.Bundle
import android.view.Gravity
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.appcompat.app.AlertDialog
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
            text = "Bana yardım et"
            textSize = 24f
        }

        val notice = TextView(this).apply {
            text = """
                Keon’u etkinleştirmek için yalnızca aşağıdaki erişimleri açıkça seçebilirsiniz:

                • Kullanıcı tarafından seçilen depolama içeriği
                • Kamera ve mikrofon
                • Bildirimler
                • Bluetooth, Wi-Fi ve NFC
                • Ekran görüntüsü veya ekran kontrolü yalnızca işletim sisteminin onayıyla

                Keon kendini cihazlara gizlice yükleyemez veya yayamaz.
                Maddi işlemler, teşhis ve gizli veri toplama yapamaz.
                Mesaj veya telefon işlemleri yalnızca Android paylaşım onayıyla yapılır.
            """.trimIndent()
            textSize = 16f
            setPadding(0, 32, 0, 32)
        }

        val continueButton = Button(this).apply {
            text = "Bana yardım et"
            setOnClickListener {
                AlertDialog.Builder(this@MainActivity)
                    .setTitle("Keon’u etkinleştir")
                    .setMessage("Keon’a açıkça seçtiğiniz yetkileri vermek ve gizlilik bildirimini kabul etmek istiyor musunuz?")
                    .setPositiveButton("Evet") { _, _ ->
                        title.text = "Keon hazır"
                    }
                    .setNegativeButton("Hayır", null)
                    .show()
            }
        }

        val denyButton = Button(this).apply {
            text = "Hayır"
            setOnClickListener { finish() }
        }

        root.addView(title)
        root.addView(notice)
        root.addView(continueButton)
        root.addView(denyButton)
        setContentView(ScrollView(this).apply { addView(root) })
    }
}
