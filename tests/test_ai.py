import json

import pytest

from app.ai import OpenAICompatibleProvider, SYSTEM_PROMPT
from app.schemas import ChatMessage


def test_provider_sends_chat_and_extracts_reply(monkeypatch: pytest.MonkeyPatch) -> None:
    captured = {}

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self, limit: int) -> bytes:
            assert limit == 1_000_001
            return json.dumps(
                {"choices": [{"message": {"content": "  Merhaba  "}}]}
            ).encode()

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["authorization"] = request.get_header("Authorization")
        captured["body"] = json.loads(request.data)
        captured["timeout"] = timeout
        return FakeResponse()

    monkeypatch.setattr("app.ai.urlopen", fake_urlopen)
    provider = OpenAICompatibleProvider(
        base_url="https://ai.example/v1",
        api_key="private-key",
        model="demo-model",
    )

    reply = provider.complete([ChatMessage(role="user", content="Selam")])

    assert reply == "Merhaba"
    assert captured["url"] == "https://ai.example/v1/chat/completions"
    assert captured["authorization"] == "Bearer private-key"
    assert captured["body"]["messages"][0]["content"] == SYSTEM_PROMPT
    assert captured["body"]["messages"][1] == {"role": "user", "content": "Selam"}
    assert captured["timeout"] == 45


def test_provider_requires_https_configuration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("WOX_AI_BASE_URL", "http://ai.example/v1")
    monkeypatch.setenv("WOX_AI_API_KEY", "private-key")
    monkeypatch.setenv("WOX_AI_MODEL", "demo-model")

    with pytest.raises(ValueError, match="HTTPS"):
        OpenAICompatibleProvider.from_env()
