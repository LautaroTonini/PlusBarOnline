from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, EmailStr, Field, StringConstraints, field_validator


def normalize_email(value: object) -> object:
    if isinstance(value, str):
        if "<" in value or ">" in value:
            raise ValueError("Ingresa solo la dirección de correo electrónico")
        return value.strip().lower()
    return value


NormalizedEmail = Annotated[EmailStr, Field(max_length=254), BeforeValidator(normalize_email)]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class PersonalData(BaseModel):
    first_name: Name
    last_name: Name
    email: NormalizedEmail
    birth_date: Annotated[
        date,
        Field(
            ge=date(1000, 1, 1),
            description="Fecha en formato AAAA-MM-DD. Debes tener 18 años cumplidos.",
        ),
    ]

    @field_validator("birth_date", mode="before")
    @classmethod
    def parse_birth_date(cls, value: object) -> date:
        if type(value) is date:
            return value
        if isinstance(value, str):
            try:
                birth_date = date.fromisoformat(value)
            except ValueError:
                pass
            else:
                if birth_date.isoformat() == value:
                    return birth_date
        raise ValueError("Usa el formato AAAA-MM-DD para la fecha de nacimiento")


class ProfileUpdate(PersonalData):
    model_config = ConfigDict(extra="forbid")


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    email: EmailStr
    birth_date: date
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: datetime
