from datetime import date

from ..models import User
from ..repositories.users import UserRepository
from ..schemas.users import ProfileUpdate
from .age import validate_adult


def update_profile(user: User, data: ProfileUpdate, users: UserRepository) -> User:
    validate_adult(data.birth_date, date.today())
    user.first_name = data.first_name
    user.last_name = data.last_name
    user.email = data.email
    user.birth_date = data.birth_date
    return users.save_profile(user)
