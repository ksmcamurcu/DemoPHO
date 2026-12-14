import os
from ipaddress import ip_address

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.ai import OpenAICompatibleProvider
from app.iso_manager import IsoManager
from app.routers import chat, engine, isos


def create_app(
    iso_manager: IsoManager | None = None, api_token: str | None = None
) -> FastAPI:
    application = FastAPI(
        title="Wox VM API",
        description="Wox'ın sınırlı ve yerel sanal makine motoru API'si.",
        version="0.2.4",
    )
    application.state.iso_manager = iso_manager or IsoManager()
    application.state.api_token = api_token
    application.state.ai_provider = OpenAICompatibleProvider.from_env()
    application.include_router(engine.router, prefix="/api/v1")
    application.include_router(isos.router, prefix="/api/v1")
    application.include_router(chat.router, prefix="/api/v1")

    @application.middleware("http")
    async def require_api_token(request: Request, call_next):
        token = request.app.state.api_token
        if (
            token
            and request.url.path != "/health"
            and request.headers.get("Authorization") != f"Bearer {token}"
        ):
            return JSONResponse(
                status_code=401,
                content={"detail": "Geçerli bir Bearer token gerekli."},
                headers={"WWW-Authenticate": "Bearer"},
            )
        return await call_next(request)

    @application.get("/health", tags=["Sistem"])
    def health() -> dict[str, str]:
        return {"status": "ok", "engine": "Wox Core"}

    return application


app = create_app()


def main() -> None:
    from app.ui import run_desktop

    host = os.getenv("WOX_API_HOST", "127.0.0.1")
    api_token = os.getenv("WOX_API_TOKEN")
    try:
        requires_token = not ip_address(host).is_loopback
    except ValueError:
        requires_token = host.lower() != "localhost"
    if requires_token and not api_token:
        raise RuntimeError(
            "Ağ erişimi için WOX_API_TOKEN ayarlayın; API kimlik doğrulamasız başlatılamaz."
        )
    app.state.api_token = api_token

    run_desktop(
        app,
        host=host,
        port=int(os.getenv("WOX_API_PORT", "8000")),
        iso_manager=app.state.iso_manager,
    )


if __name__ == "__main__":
    main()
