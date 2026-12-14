from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.router import create_api_router
from .config import Settings, settings


def create_app(config: Settings = settings) -> FastAPI:
    registration_enabled = config.app_environment == "development" or config.registration_enabled
    app = FastAPI(title="PlusBar Online")
    app.state.config = config
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization"],
    )
    app.include_router(create_api_router(registration_enabled))
    return app


app = create_app()
