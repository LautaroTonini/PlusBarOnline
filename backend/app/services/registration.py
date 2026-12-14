from argon2 import PasswordHasher

from ..models import User
from ..repositories.users import EmailAlreadyRegistered, UserRepository
from ..schemas.registration import RegistrationRequest


password_hasher = PasswordHasher()


def register_user(request: RegistrationRequest, users: UserRepository) -> User:
    if users.email_exists(request.email):
        raise EmailAlreadyRegistered

    user = User(
        first_name=request.first_name,
        last_name=request.last_name,
        email=request.email,
        password_hash=password_hasher.hash(request.password.get_secret_value()),
        birth_date=request.birth_date,
    )
    return users.create(user)
