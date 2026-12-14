from datetime import date

from ..models import User
from ..repositories.users import EmailAlreadyRegistered, UserRepository
from ..schemas.registration import RegistrationRequest
from .age import validate_adult
from .passwords import password_hasher


def register_user(request: RegistrationRequest, users: UserRepository) -> User:
    validate_adult(request.birth_date, date.today())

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
