from collections.abc import Awaitable, Callable
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.routing import APIRoute
from sqlalchemy.orm import Session

from ..database import get_session
from ..models import User
from ..repositories.users import EmailAlreadyRegistered, UserRepository
from ..schemas.registration import (
    RegistrationConflict,
    RegistrationRequest,
    RegistrationResponse,
    RegistrationValidationError,
)
from ..services.age import InvalidBirthDate
from ..services.registration import register_user


class RegistrationRoute(APIRoute):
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


registration_router = APIRouter(prefix="/auth", tags=["Autenticación"], route_class=RegistrationRoute)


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

    Requiere un correo único y una contraseña de 15 a 128 caracteres.
    """
    try:
        return register_user(request, UserRepository(session))
    except InvalidBirthDate as error:
        raise RequestValidationError(
            [{"loc": ("body", "birth_date"), "msg": str(error), "type": "value_error"}]
        ) from None
    except EmailAlreadyRegistered:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El correo electrónico ya está registrado",
        ) from None
