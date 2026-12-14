from secrets import token_urlsafe

from argon2.exceptions import InvalidHashError, VerificationError

from ..models import User
from ..repositories.users import UserRepository
from ..schemas.authentication import LoginRequest
from .passwords import password_hasher


class InvalidCredentials(Exception):
    pass


dummy_password_hash = password_hasher.hash(token_urlsafe(32))


def authenticate_user(request: LoginRequest, users: UserRepository) -> User:
    user = users.get_by_email(request.email)
    # Run Argon2 even when the email does not exist to reduce timing differences.
    password_hash = user.password_hash if user else dummy_password_hash
    try:
        password_hasher.verify(password_hash, request.password.get_secret_value())
    except (InvalidHashError, VerificationError):
        raise InvalidCredentials from None

    if user is None or not user.is_active:
        raise InvalidCredentials
    return user
