from typing import Annotated, Literal

from pydantic import BaseModel, Field, SecretStr

from .users import NormalizedEmail


class LoginRequest(BaseModel):
    email: NormalizedEmail
    password: Annotated[SecretStr, Field(min_length=1, max_length=128)]


class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
