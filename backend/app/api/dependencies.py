from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from sqlalchemy.orm import Session

from ..config import Settings
from ..database import get_session
from ..models import User
from ..repositories.users import UserRepository
from ..services.tokens import get_token_user_id


bearer_auth = HTTPBearer(scheme_name="BearerAuth", bearerFormat="JWT", auto_error=False)


def unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def require_auth_config(request: Request) -> Settings:
    config: Settings = request.app.state.config
    if not config.jwt_secret_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Autenticación no disponible",
        )
    return config


def get_current_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_auth)],
    session: Annotated[Session, Depends(get_session)],
) -> User:
    error_message = "Token inválido o expirado"
    if credentials is None:
        raise unauthorized(error_message)

    config = require_auth_config(request)
    try:
        user_id = get_token_user_id(credentials.credentials, config.jwt_secret_key.get_secret_value())
    except InvalidTokenError:
        raise unauthorized(error_message) from None

    user = UserRepository(session).get_by_id(user_id)
    if user is None or not user.is_active:
        raise unauthorized(error_message)
    return user
