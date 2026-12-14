from typing import Annotated, Protocol

from fastapi import APIRouter, HTTPException, Request

from app.ai import AIProviderError
from app.schemas import ChatMessage, ChatRequest, ChatResponse


class ChatProvider(Protocol):
    def complete(self, messages: list[ChatMessage]) -> str: ...


router = APIRouter(prefix="/chat", tags=["DemoPHO AI"])


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    provider: ChatProvider | None = request.app.state.ai_provider
    if provider is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "AI sağlayıcısı ayarlı değil. WOX_AI_BASE_URL, WOX_AI_API_KEY "
                "ve WOX_AI_MODEL yapılandırılmalıdır."
            ),
        )
    try:
        return ChatResponse(reply=provider.complete(payload.messages))
    except AIProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
