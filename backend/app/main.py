from asyncio import Semaphore

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.router import create_api_router
from .config import Settings, settings
from .services.chat_limits import ChatRateLimiter
from .services.gemini_provider import GeminiProvider


def create_app(config: Settings = settings) -> FastAPI:
    registration_enabled = config.app_environment == "development" or config.registration_enabled
    app = FastAPI(title="PlusBar Online")
    app.state.config = config
    app.state.chat_limiter = ChatRateLimiter(config.chat_rate_limit_per_minute)
    app.state.chat_provider_gate = Semaphore(4)
    app.state.chat_provider = GeminiProvider(config) if config.gemini_api_key else None
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization"],
        expose_headers=["Retry-After"],
    )
    app.include_router(create_api_router(registration_enabled))
    return app


app = create_app()
