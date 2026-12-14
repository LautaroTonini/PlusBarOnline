from pathlib import Path
from typing import Literal

from pydantic import Field, HttpUrl, SecretStr, TypeAdapter, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    app_environment: Literal["development", "production"] = "production"
    registration_enabled: bool = False
    jwt_secret_key: SecretStr = SecretStr("")
    jwt_access_token_minutes: int = Field(default=30, ge=1, le=1440)
    chat_provider_url: str = ""
    chat_provider_api_key: SecretStr = SecretStr("")
    chat_provider_model: str = Field(default="", max_length=120)
    chat_provider_timeout_seconds: float = Field(default=5, ge=0.5, le=15)
    chat_rate_limit_per_minute: int = Field(default=12, ge=1, le=60)
    mysql_host: str = "127.0.0.1"
    mysql_port: int = Field(default=3306, ge=1, le=65535)
    mysql_database: str = "plusbar"
    mysql_user: str = "plusbar"
    mysql_password: SecretStr = SecretStr("")
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    @field_validator("chat_provider_url")
    @classmethod
    def validate_chat_provider_url(cls, value: str) -> str:
        if not value:
            return ""
        url = TypeAdapter(HttpUrl).validate_python(value)
        if url.scheme != "https" or url.username or url.password or url.query or url.fragment:
            raise ValueError("CHAT_PROVIDER_URL debe ser una URL HTTPS sin credenciales ni parámetros.")
        return str(url)

    @model_validator(mode="after")
    def validate_chat_provider(self) -> "Settings":
        configured = (bool(self.chat_provider_url), bool(self.chat_provider_api_key), bool(self.chat_provider_model))
        if any(configured) and not all(configured):
            raise ValueError("Configurá URL, modelo y clave del proveedor de chat juntos.")
        return self

    @field_validator("jwt_secret_key")
    @classmethod
    def validate_jwt_secret_key(cls, secret: SecretStr) -> SecretStr:
        key = secret.get_secret_value()
        if key and (not key.strip() or len(key.encode("utf-8")) < 32):
            raise ValueError("JWT_SECRET_KEY debe tener al menos 32 bytes")
        return secret


settings = Settings()
