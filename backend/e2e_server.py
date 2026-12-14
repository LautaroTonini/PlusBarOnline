"""Run the application against the isolated Playwright database."""

import json
import os
from contextvars import ContextVar
from datetime import timedelta
from secrets import compare_digest
from uuid import UUID


gemini_mode = ContextVar("e2e_gemini_mode", default="selection")


def configure_environment() -> tuple[int, str]:
    db_port = int(os.environ.get("E2E_MYSQL_PORT", "0"))
    password = os.environ.get("E2E_MYSQL_PASSWORD", "")
    control_key = os.environ.get("E2E_CONTROL_KEY", "")
    api_port = int(os.environ.get("E2E_API_PORT", "18081"))
    frontend_port = int(os.environ.get("E2E_FRONTEND_PORT", "15173"))
    if not password or len(control_key) < 32 or not 1024 <= db_port <= 65535 or db_port == 3306:
        raise SystemExit("E2E requiere MySQL de pruebas en un puerto dedicado y E2E_MYSQL_PASSWORD.")
    if not all(1024 <= port <= 65535 for port in (api_port, frontend_port)):
        raise SystemExit("Puertos E2E inválidos.")

    os.environ.update({
        "MYSQL_HOST": "127.0.0.1",
        "MYSQL_PORT": str(db_port),
        "MYSQL_DATABASE": "plusbar_e2e",
        "MYSQL_USER": "plusbar_e2e",
        "MYSQL_PASSWORD": password,
        "APP_ENVIRONMENT": "development",
        "JWT_SECRET_KEY": control_key,
        "JWT_ACCESS_TOKEN_MINUTES": "30",
        "GEMINI_API_KEY": "playwright-simulated",
        "GEMINI_MODEL": "gemini-3.1-flash-lite",
        "GEMINI_MAX_OUTPUT_TOKENS": "512",
        "GEMINI_COOLDOWN_SECONDS": "60",
        "CHAT_PROVIDER_TIMEOUT_SECONDS": "5",
        "CHAT_RATE_LIMIT_PER_MINUTE": "5",
        "CORS_ORIGINS": json.dumps([f"http://127.0.0.1:{frontend_port}"]),
    })
    return api_port, control_key


class SimulatedGemini:
    """Implement the SDK methods exercised by the real Gemini strategy."""

    def __init__(self, **_):
        self.aio = self
        self.models = self

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        return False

    async def generate_content(self, *, model, contents, config):
        from google.genai import errors, types

        if gemini_mode.get() == "unavailable":
            raise errors.ServerError(503, {"error": {"message": "E2E simulated provider unavailable"}})
        context = json.loads(contents[0].parts[0].text)
        if config.tools:
            part = types.Part.from_function_call(name="search_products", args={})
        else:
            rows = []
            if len(contents[0].parts) > 1:
                [results] = json.loads(contents[0].parts[1].text)["tool_results"]
                rows = results["result"]["products"]
            part = types.Part.from_text(text=json.dumps({
                "product_ids": [row["id"] for row in rows[:2]],
                "recipe_ids": context["recipe_ids"][:1],
            }))
        return types.GenerateContentResponse(candidates=[types.Candidate(
            content=types.Content(role="model", parts=[part]), finish_reason="STOP",
        )])


def main() -> None:
    api_port, control_key = configure_environment()

    import uvicorn
    from fastapi import HTTPException, Request
    from sqlalchemy.orm import Session

    from app.config import settings
    from app.database import engine
    from app.main import create_app
    from app.models import User
    from app.seed import main as migrate
    from app.services.gemini_provider import GeminiProvider
    from app.services.tokens import create_access_token

    if migrate():
        raise SystemExit(1)

    app = create_app(settings)
    app.state.chat_provider = GeminiProvider(settings, client_factory=SimulatedGemini)

    @app.middleware("http")
    async def isolate_chat(request: Request, call_next):
        if request.url.path != "/api/v1/chat/messages":
            return await call_next(request)
        identifier = request.query_params.get("e2e_client")
        if identifier:
            request.scope["client"] = (f"e2e-{UUID(identifier)}", 0)
        token = gemini_mode.set(request.query_params.get("e2e_gemini", "selection"))
        try:
            return await call_next(request)
        finally:
            gemini_mode.reset(token)

    @app.post("/__e2e/users/{user_id}/{action}", include_in_schema=False)
    def configure_user(request: Request, user_id: int, action: str):
        if not compare_digest(request.headers.get("X-E2E-Control", ""), control_key):
            raise HTTPException(404)
        with Session(engine) as session:
            user = session.get(User, user_id)
            if user is None:
                raise HTTPException(404)
            if action == "admin":
                user.is_admin = True
                session.commit()
                return {"id": user_id}
            if action == "expired-token":
                return {"token": create_access_token(user_id, control_key, timedelta(minutes=-1))}
        raise HTTPException(404)

    uvicorn.run(app, host="127.0.0.1", port=api_port, access_log=False)


if __name__ == "__main__":
    main()
