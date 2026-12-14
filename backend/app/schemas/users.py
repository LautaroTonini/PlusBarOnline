from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, EmailStr, Field


def normalize_email(value: object) -> object:
    if isinstance(value, str):
        if "<" in value or ">" in value:
            raise ValueError("Ingresa solo la dirección de correo electrónico")
        return value.strip().lower()
    return value


NormalizedEmail = Annotated[EmailStr, Field(max_length=254), BeforeValidator(normalize_email)]


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    email: EmailStr
    birth_date: date
    is_active: bool
    created_at: datetime
    updated_at: datetime
