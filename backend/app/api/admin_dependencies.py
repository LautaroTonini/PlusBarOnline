from typing import Annotated

from fastapi import Depends, HTTPException, status

from ..models import User
from .dependencies import get_current_user


def get_admin_user(user: Annotated[User, Depends(get_current_user)]) -> User:
    if not user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta operación requiere una cuenta administradora.",
        )
    return user
