from collections.abc import Awaitable, Callable
from datetime import timedelta
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.routing import APIRoute
from sqlalchemy.orm import Session

from ..config import Settings
from ..database import get_session
from ..models import User
from ..repositories.users import EmailAlreadyRegistered, UserRepository
from ..schemas.authentication import AccessTokenResponse, LoginRequest
from ..schemas.registration import (
    RegistrationConflict,
    RegistrationRequest,
    RegistrationResponse,
    RegistrationValidationError,
)
from ..schemas.users import ProfileUpdate, UserResponse
from ..services.age import InvalidBirthDate
from ..services.authentication import InvalidCredentials, authenticate_user
from ..services.profile import update_profile
from ..services.registration import register_user
from ..services.tokens import create_access_token
from .dependencies import get_current_user, require_auth_config, unauthorized


class AuthRoute(APIRoute):
    def get_route_handler(self) -> Callable[[Request], Awaitable[Response]]:
        route_handler = super().get_route_handler()

        async def handle(request: Request) -> Response:
            try:
                return await route_handler(request)
            except RequestValidationError as error:
                # Validation errors can include input values or the entire request body.
                details = [
                    {"loc": issue["loc"], "msg": issue["msg"], "type": issue["type"]}
                    for issue in error.errors()
                ]
                return JSONResponse(
                    status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
                    content={"detail": details},
                )

        return handle


auth_router = APIRouter(prefix="/auth", tags=["Autenticación"], route_class=AuthRoute)
registration_router = APIRouter(prefix="/auth", tags=["Autenticación"], route_class=AuthRoute)
disabled_registration_router = APIRouter(prefix="/auth")


def birth_date_error(error: InvalidBirthDate) -> RequestValidationError:
    return RequestValidationError(
        [{"loc": ("body", "birth_date"), "msg": str(error), "type": "value_error"}]
    )


def email_conflict() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="El correo electrónico ya está registrado",
    )


@disabled_registration_router.post("/register", include_in_schema=False)
def registration_disabled() -> None:
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="El registro no está habilitado en este entorno.",
    )


@auth_router.post(
    "/login",
    summary="Iniciar sesión",
    response_description="Token JWT de acceso",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Correo o contraseña incorrectos"},
        HTTPStatus.UNPROCESSABLE_ENTITY: {
            "model": RegistrationValidationError,
            "description": "Datos de inicio de sesión inválidos",
        },
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Autenticación sin configurar"},
    },
)
def login(
    request: LoginRequest,
    response: Response,
    session: Annotated[Session, Depends(get_session)],
    config: Annotated[Settings, Depends(require_auth_config)],
) -> AccessTokenResponse:
    """Valida las credenciales de una cuenta activa y emite un token Bearer."""
    try:
        user = authenticate_user(request, UserRepository(session))
    except InvalidCredentials:
        raise unauthorized("Correo o contraseña incorrectos") from None

    duration = timedelta(minutes=config.jwt_access_token_minutes)
    token = create_access_token(user.id, config.jwt_secret_key.get_secret_value(), duration)
    response.headers["Cache-Control"] = "no-store"
    return AccessTokenResponse(access_token=token, expires_in=int(duration.total_seconds()))


@auth_router.get(
    "/me",
    summary="Consultar el usuario autenticado",
    response_model=UserResponse,
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Token inválido, expirado o usuario inactivo"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Autenticación sin configurar"},
    },
)
def me(response: Response, user: Annotated[User, Depends(get_current_user)]) -> User:
    """Devuelve el perfil de la cuenta activa asociada al token Bearer."""
    response.headers["Cache-Control"] = "no-store"
    return user


@auth_router.put(
    "/me",
    summary="Actualizar los datos personales",
    response_model=UserResponse,
    responses={
        401: {"description": "Sesión inválida"},
        409: {"model": RegistrationConflict, "description": "Correo ya registrado"},
        422: {"model": RegistrationValidationError, "description": "Datos personales inválidos"},
    },
)
def edit_me(
    data: ProfileUpdate,
    response: Response,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
) -> User:
    """Actualiza nombre, apellido, correo y fecha de nacimiento de la cuenta autenticada."""
    response.headers["Cache-Control"] = "no-store"
    try:
        return update_profile(user, data, UserRepository(session))
    except InvalidBirthDate as error:
        raise birth_date_error(error) from None
    except EmailAlreadyRegistered:
        raise email_conflict() from None


@registration_router.post(
    "/register",
    summary="Registrar un usuario",
    status_code=status.HTTP_201_CREATED,
    response_description="Usuario registrado",
    response_model=RegistrationResponse,
    responses={
        status.HTTP_409_CONFLICT: {"model": RegistrationConflict, "description": "Correo ya registrado"},
        HTTPStatus.UNPROCESSABLE_ENTITY: {
            "model": RegistrationValidationError,
            "description": "Datos inválidos, fecha de nacimiento futura o edad menor de 18 años",
        },
    },
)
def register(
    request: RegistrationRequest,
    session: Annotated[Session, Depends(get_session)],
) -> User:
    """Crea una cuenta para una persona de 18 años cumplidos o más.

    Requiere un correo único y una contraseña de 8 a 128 caracteres, con una letra y un símbolo o signo de puntuación.
    """
    try:
        return register_user(request, UserRepository(session))
    except InvalidBirthDate as error:
        raise birth_date_error(error) from None
    except EmailAlreadyRegistered:
        raise email_conflict() from None
