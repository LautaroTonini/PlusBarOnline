from typing import Annotated, Literal
from unicodedata import category

from pydantic import (
    BaseModel,
    Field,
    SecretStr,
    field_validator,
)

from .users import PersonalData, UserResponse


class RegistrationRequest(PersonalData):
    password: Annotated[
        SecretStr,
        Field(min_length=8, max_length=128, description="Incluye al menos una letra y un carácter especial."),
    ]

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: SecretStr) -> SecretStr:
        value = password.get_secret_value()
        if not value.strip() or len(set(value)) == 1:
            raise ValueError("Elige una contraseña que no consista en espacios o un solo carácter repetido")
        if not any(character.isalpha() for character in value) or not any(
            category(character).startswith(("P", "S")) for character in value
        ):
            raise ValueError("Incluí al menos una letra y un carácter especial, como !, # o @")
        return password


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
