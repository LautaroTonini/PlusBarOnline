from datetime import date
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    Field,
    SecretStr,
    StringConstraints,
    field_validator,
)

from .users import NormalizedEmail, UserResponse


Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class RegistrationRequest(BaseModel):
    first_name: Name
    last_name: Name
    email: NormalizedEmail
    password: Annotated[SecretStr, Field(min_length=15, max_length=128)]
    birth_date: Annotated[
        date,
        Field(
            ge=date(1000, 1, 1),
            description="Fecha de nacimiento en formato AAAA-MM-DD. Debes tener 18 años cumplidos.",
        ),
    ]

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: SecretStr) -> SecretStr:
        value = password.get_secret_value()
        if not value.strip() or len(set(value)) == 1:
            raise ValueError("Elige una contraseña que no consista en espacios o un solo carácter repetido")
        return password

    @field_validator("birth_date", mode="before")
    @classmethod
    def validate_birth_date(cls, value: object) -> date:
        if type(value) is date:
            birth_date = value
        elif isinstance(value, str):
            try:
                birth_date = date.fromisoformat(value)
            except ValueError:
                raise ValueError("Usa el formato AAAA-MM-DD para la fecha de nacimiento") from None
            if birth_date.isoformat() != value:
                raise ValueError("Usa el formato AAAA-MM-DD para la fecha de nacimiento")
        else:
            raise ValueError("Usa el formato AAAA-MM-DD para la fecha de nacimiento")
        return birth_date


class RegistrationResponse(UserResponse):
    pass


class RegistrationConflict(BaseModel):
    detail: Literal["El correo electrónico ya está registrado"]


class RegistrationValidationIssue(BaseModel):
    loc: list[str | int]
    msg: str
    type: str


class RegistrationValidationError(BaseModel):
    detail: list[RegistrationValidationIssue]
