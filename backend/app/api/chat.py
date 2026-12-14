from asyncio import Semaphore
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from ..database import get_session
from ..schemas.chat import ChatRequest, ChatResponse
from ..services.age import InvalidBirthDate, validate_adult
from ..services.chat import ChatContext, chat_response, live_products, prepare_chat
from ..services.chat_provider import ChatProvider, ProviderUnavailable
from .dependencies import bearer_auth, get_current_user


MAX_REQUEST_BYTES = 16_384


class BoundedChatRoute(APIRoute):
    def get_route_handler(self):
        original = super().get_route_handler()

        async def handle(request: Request):
            client = request.client.host if request.client else "unknown"
            retry = request.app.state.chat_limiter.retry_after(client)
            if retry is not None:
                raise HTTPException(429, "Probá de nuevo en unos segundos.", headers={"Retry-After": str(retry)})

            content = bytearray()
            async for chunk in request.stream():
                if len(content) + len(chunk) > MAX_REQUEST_BYTES:
                    raise HTTPException(413, "El mensaje o historial es demasiado largo.")
                content.extend(chunk)

            async def receive_body():
                if content:
                    body = bytes(content)
                    content.clear()
                    return {"type": "http.request", "body": body, "more_body": False}
                return {"type": "http.request", "body": b"", "more_body": False}

            try:
                return await original(Request(request.scope, receive_body))
            except RequestValidationError:
                return JSONResponse({"detail": "Revisá el mensaje y el historial de la consulta."}, status_code=422)

        return handle


chat_router = APIRouter(prefix="/chat", tags=["Asistente"], route_class=BoundedChatRoute)


def get_chat_context(
    payload: ChatRequest,
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_auth)],
    session: Annotated[Session, Depends(get_session)],
) -> ChatContext:
    adult = False
    if credentials or "authorization" in request.headers:
        user = get_current_user(request, credentials, session)
        try:
            validate_adult(user.birth_date, date.today())
            adult = True
        except InvalidBirthDate:
            pass

    context = prepare_chat(session, payload, adult)
    session.rollback()
    return context


@chat_router.post(
    "/messages",
    summary="Consultar a PlusTender",
    description=(
        "Devuelve recetas y recomendaciones en español. Las fichas de productos usan datos verificados "
        "de precio, promoción y stock. El mensaje y el historial se procesan localmente. "
        "Gemini puede ordenar referencias para adultos autenticados si está habilitado."
    ),
    openapi_extra={"security": [{}]},
    responses={
        401: {"description": "Credencial de sesión inválida"},
        413: {"description": "Solicitud demasiado larga"},
        422: {"description": "Mensaje o historial inválido"},
        429: {"description": "Límite de consultas alcanzado"},
    },
)
async def chat_message(
    request: Request,
    context: Annotated[ChatContext, Depends(get_chat_context)],
    session: Annotated[Session, Depends(get_session)],
) -> ChatResponse:
    provider: ChatProvider | None = request.app.state.chat_provider
    gate: Semaphore = request.app.state.chat_provider_gate
    references = None
    provider_failed = False
    if (
        provider is not None and context.provider_allowed and not context.responsible_limit
        and (context.provider_product_ids or context.recipes)
    ):
        if gate.locked():
            provider_failed = True
        else:
            try:
                async with gate:
                    bind = session.get_bind()

                    # A timed-out lookup cannot share the fallback response's session.
                    def lookup_catalog(ids: list[int]):
                        with Session(bind) as tool_session:
                            return live_products(tool_session, ids, context.alcohol_allowed)

                    async def lookup(ids: list[int]):
                        return await run_in_threadpool(lookup_catalog, ids)

                    references = await provider.select(context, lookup)
            except ProviderUnavailable:
                provider_failed = True
    return await run_in_threadpool(chat_response, session, context, references, provider_failed)
