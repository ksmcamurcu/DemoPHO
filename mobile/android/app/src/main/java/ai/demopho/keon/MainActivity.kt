package com.keon.ai.x.dark

import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.text.InputType
import android.view.Gravity
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.nio.charset.StandardCharsets
import java.util.concurrent.Executors

class MainActivity : AppCompatActivity() {
    private val executor = Executors.newSingleThreadExecutor()
    private val mainHandler = Handler(Looper.getMainLooper())
    private val conversation = mutableListOf<Pair<String, String>>()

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
                Sohbet edebilmek için HTTPS kullanan DemoPHO API adresini gir.
                Model anahtarı sunucu yapılandırmasında saklanır; bu uygulamaya yazılmaz.
                AI Windows, Linux, Android ve iOS için yazılım taslağı/kod önerisi verebilir.
                Üretilen kod otomatik çalıştırılmaz veya cihazlara yüklenmez.
            """.trimIndent()
            textSize = 16f
            setPadding(0, 32, 0, 32)
        }

        val chatOutput = TextView(this).apply {
            text = "DemoPHO AI API adresini girerek sohbeti başlat."
            textSize = 16f
            setPadding(0, 16, 0, 16)
        }

        val apiUrl = EditText(this).apply {
            hint = "https://sunucu-adresi"
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_URI
        }

        val apiToken = EditText(this).apply {
            hint = "API erişim tokeni (isteğe bağlı)"
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
        }

        val chatInput = EditText(this).apply {
            hint = "Mesajını yaz"
        }

        val askButton = Button(this)
        askButton.text = "DemoPHO’ya sor"
        askButton.setOnClickListener {
                val request = chatInput.text.toString().trim()
                val endpoint = apiUrl.text.toString().trim().trimEnd('/')
                val token = apiToken.text.toString().trim()
                if (request.isEmpty()) {
                    chatOutput.text = "Bir mesaj yaz."
                } else if (!endpoint.startsWith("https://")) {
                    chatOutput.text = "Güvenli bağlantı için HTTPS API adresi gerekli."
                } else {
                    chatOutput.text = "DemoPHO yanıtlıyor…"
                    chatInput.text.clear()
                    conversation.add("user" to request)
                    while (conversation.size > 30) conversation.removeAt(0)
                    askButton.isEnabled = false
                    val outgoingMessages = conversation.toList()
                    executor.execute {
                        val result = sendChat(endpoint, token, outgoingMessages)
                        mainHandler.post {
                            if (result.first) {
                                conversation.add("assistant" to result.second)
                            } else {
                                conversation.removeAt(conversation.lastIndex)
                            }
                            askButton.isEnabled = true
                            chatOutput.text = result.second
                    }
                }
            }
        }

        root.addView(title)
        root.addView(notice)
        root.addView(chatOutput)
        root.addView(apiUrl)
        root.addView(apiToken)
        root.addView(chatInput)
        root.addView(askButton)
        setContentView(ScrollView(this).apply { addView(root) })
    }

    private fun sendChat(
        endpoint: String,
        token: String,
        messages: List<Pair<String, String>>,
    ): Pair<Boolean, String> {
        var connection: HttpURLConnection? = null
        return try {
            val url = URL("$endpoint/api/v1/chat")
            connection = (url.openConnection() as HttpURLConnection).apply {
                requestMethod = "POST"
                connectTimeout = 15_000
                readTimeout = 60_000
                doOutput = true
                instanceFollowRedirects = false
                setRequestProperty("Content-Type", "application/json")
                if (token.isNotEmpty()) setRequestProperty("Authorization", "Bearer $token")
            }
            val messageArray = JSONArray()
            messages.forEach { (role, content) ->
                messageArray.put(JSONObject().put("role", role).put("content", content))
            }
            val body = JSONObject().put("messages", messageArray)
                .toString().toByteArray(StandardCharsets.UTF_8)
            connection.outputStream.use { it.write(body) }
            val status = connection.responseCode
            val stream = if (status in 200..299) connection.inputStream else connection.errorStream
            val payload = stream?.bufferedReader()?.use { it.readText() }.orEmpty()
            val json = JSONObject(payload)
            if (status in 200..299) {
                true to json.getString("reply")
            } else {
                false to (json.optString("detail").ifBlank { "API isteği başarısız oldu ($status)." })
            }
        } catch (error: Exception) {
            false to "DemoPHO API bağlantısı başarısız: ${error.message ?: "bilinmeyen hata"}"
        } finally {
            connection?.disconnect()
        }
    }

    override fun onDestroy() {
        executor.shutdownNow()
        super.onDestroy()
    }
}
