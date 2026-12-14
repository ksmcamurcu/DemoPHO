import json
import os
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.schemas import ChatMessage


SYSTEM_PROMPT = (
    "You are DemoPHO, a helpful software design and coding assistant. "
    "Help users plan software, applications, and operating systems for platforms "
    "including Windows, Linux, Android, and iOS. Provide code and test suggestions "
    "as text only. Never claim to have executed, installed, signed, or published "
    "generated code. Do not autonomously access devices, copy or spread software, "
    "send messages, place calls, or perform financial or diagnostic actions."
)


class AIProviderError(RuntimeError):
    pass


@dataclass(frozen=True)
class OpenAICompatibleProvider:
    base_url: str
    api_key: str
    model: str
    timeout_seconds: float = 45

    @classmethod
    def from_env(cls) -> "OpenAICompatibleProvider | None":
        base_url = os.getenv("WOX_AI_BASE_URL", "").strip().rstrip("/")
        api_key = os.getenv("WOX_AI_API_KEY", "").strip()
        model = os.getenv("WOX_AI_MODEL", "").strip()
        if not (base_url and api_key and model):
            return None
        if not base_url.startswith("https://"):
            raise ValueError("WOX_AI_BASE_URL HTTPS olmalıdır.")
        return cls(base_url=base_url, api_key=api_key, model=model)

    def complete(self, messages: list[ChatMessage]) -> str:
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                *[
                    {"role": message.role, "content": message.content}
                    for message in messages
                ],
            ],
        }
        request = Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                response_body = response.read(1_000_001)
                if len(response_body) > 1_000_000:
                    raise AIProviderError("AI sağlayıcısı yanıt sınırını aştı.")
                payload = json.loads(response_body)
        except AIProviderError:
            raise
        except HTTPError as exc:
            raise AIProviderError(
                f"AI sağlayıcısı HTTP {exc.code} yanıtı verdi."
            ) from exc
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise AIProviderError("AI sağlayıcısına bağlanılamadı.") from exc

        try:
            content = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise AIProviderError("AI sağlayıcısı geçersiz yanıt döndürdü.") from exc
        if not isinstance(content, str) or not content.strip():
            raise AIProviderError("AI sağlayıcısı boş yanıt döndürdü.")
        return content.strip()
