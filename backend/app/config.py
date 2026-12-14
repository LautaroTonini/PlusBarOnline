from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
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
    gemini_api_key: SecretStr = SecretStr("")
    gemini_model: str = Field(default="gemini-3.1-flash-lite", max_length=120, pattern=r"^gemini-[a-z0-9][a-z0-9.-]*$")
    gemini_max_output_tokens: int = Field(default=512, ge=128, le=1024)
    gemini_cooldown_seconds: int = Field(default=60, ge=1, le=300)
    chat_provider_timeout_seconds: float = Field(default=15, ge=0.5, le=15)
    chat_rate_limit_per_minute: int = Field(default=12, ge=1, le=60)
    mysql_host: str = "127.0.0.1"
    mysql_port: int = Field(default=3306, ge=1, le=65535)
    mysql_database: str = "plusbar"
    mysql_user: str = "plusbar"
    mysql_password: SecretStr = SecretStr("")
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    @field_validator("gemini_api_key")
    @classmethod
    def normalize_gemini_api_key(cls, secret: SecretStr) -> SecretStr:
        return SecretStr(secret.get_secret_value().strip())

    @field_validator("jwt_secret_key")
    @classmethod
    def validate_jwt_secret_key(cls, secret: SecretStr) -> SecretStr:
        key = secret.get_secret_value()
        if key and (not key.strip() or len(key.encode("utf-8")) < 32):
            raise ValueError("JWT_SECRET_KEY debe tener al menos 32 bytes")
        return secret


settings = Settings()
