from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    Field,
    SecretStr,
    field_validator,
)

from .users import PersonalData, UserResponse


class RegistrationRequest(PersonalData):
    password: Annotated[SecretStr, Field(min_length=15, max_length=128)]

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: SecretStr) -> SecretStr:
        value = password.get_secret_value()
        if not value.strip() or len(set(value)) == 1:
            raise ValueError("Elige una contraseña que no consista en espacios o un solo carácter repetido")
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
