from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe

import jwt
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.config import Settings
from app.main import create_app
from app.models import User
from app.services.tokens import ALGORITHM, AUDIENCE, ISSUER, create_access_token


LOGIN_PATH = "/api/v1/auth/login"
ME_PATH = "/api/v1/auth/me"


@pytest.fixture
def auth_config(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", token_urlsafe(48))
    monkeypatch.setenv("JWT_ACCESS_TOKEN_MINUTES", "7")
    return Settings(_env_file=None, app_environment="development")


@pytest.fixture
def client(api_engine, auth_config):
    with TestClient(create_app(auth_config)) as client:
        yield client


@pytest.fixture
def credentials():
    return {"email": "  Ines@EXAMPLE.COM  ", "password": f"Ax!{token_urlsafe(24)}"}


@pytest.fixture
def registered_user(client, credentials):
    response = client.post(
        "/api/v1/auth/register",
        json={**credentials, "first_name": "Inés", "last_name": "Pérez", "birth_date": "1996-05-20"},
    )
    assert response.status_code == 201
    return response.json()


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_registered_user_can_log_in_and_read_own_profile(client, auth_config, credentials, registered_user):
    login = client.post(LOGIN_PATH, json=credentials)

    assert login.status_code == 200
    assert login.headers["Cache-Control"] == "no-store"
    token = login.json()
    assert set(token) == {"access_token", "token_type", "expires_in"}
    assert token["token_type"] == "bearer"
    assert token["expires_in"] == 420
    claims = jwt.decode(
        token["access_token"],
        auth_config.jwt_secret_key.get_secret_value(),
        algorithms=["HS256"],
        issuer=ISSUER,
        audience=AUDIENCE,
    )
    assert set(claims) == {"sub", "iss", "aud", "iat", "exp"}
    assert claims["sub"] == str(registered_user["id"])
    assert claims["exp"] - claims["iat"] == 420

    profile = client.get(ME_PATH, headers=bearer(token["access_token"]))

    assert profile.status_code == 200
    assert profile.headers["Cache-Control"] == "no-store"
    assert profile.json() == registered_user
    assert "password_hash" not in profile.json()
    assert "password" not in profile.json()


def test_login_errors_are_identical_for_wrong_unknown_and_inactive_credentials(
    client, api_engine, credentials, registered_user
):
    wrong = client.post(LOGIN_PATH, json={**credentials, "password": token_urlsafe(24)})
    unknown = client.post(LOGIN_PATH, json={**credentials, "email": "unknown@example.com"})
    with Session(api_engine) as session:
        session.get(User, registered_user["id"]).is_active = False
        session.commit()
    inactive = client.post(LOGIN_PATH, json=credentials)

    for response in (wrong, unknown, inactive):
        assert response.status_code == 401
        assert response.headers["WWW-Authenticate"] == "Bearer"
        assert response.json() == {"detail": "Correo o contraseña incorrectos"}


@pytest.mark.parametrize("remove_user", [False, True])
def test_issued_token_stops_working_when_account_is_inactive_or_removed(
    client, api_engine, credentials, registered_user, remove_user
):
    login = client.post(LOGIN_PATH, json=credentials)
    assert login.status_code == 200
    headers = bearer(login.json()["access_token"])
    assert client.get(ME_PATH, headers=headers).status_code == 200

    with Session(api_engine) as session:
        user = session.get(User, registered_user["id"])
        if remove_user:
            session.delete(user)
        else:
            user.is_active = False
        session.commit()

    profile = client.get(ME_PATH, headers=headers)
    assert profile.status_code == 401
    assert profile.json() == {"detail": "Token inválido o expirado"}


def test_rejects_absent_malformed_expired_and_wrongly_signed_tokens(client, auth_config, registered_user):
    user_id = registered_user["id"]
    key = auth_config.jwt_secret_key.get_secret_value()
    expired = create_access_token(user_id, key, timedelta(seconds=-1))
    other_key = create_access_token(user_id, token_urlsafe(48), timedelta(minutes=1))
    inputs = [{}, {"Authorization": "Basic credentials"}, bearer("invalid"), bearer(expired), bearer(other_key)]

    for headers in inputs:
        response = client.get(ME_PATH, headers=headers)
        assert response.status_code == 401
        assert response.headers["WWW-Authenticate"] == "Bearer"
        assert response.json() == {"detail": "Token inválido o expirado"}


@pytest.mark.parametrize(
    "changes",
    [{"aud": "another-api"}, {"iss": "another-issuer"}, {"exp": None}, {"sub": "invalid"}],
)
def test_rejects_invalid_required_claims(client, auth_config, registered_user, changes):
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(registered_user["id"]), "iss": ISSUER, "aud": AUDIENCE,
        "iat": now, "exp": now + timedelta(minutes=1),
    }
    claims.update(changes)
    token = jwt.encode(
        {name: value for name, value in claims.items() if value is not None},
        auth_config.jwt_secret_key.get_secret_value(),
        algorithm=ALGORITHM,
    )

    assert client.get(ME_PATH, headers=bearer(token)).status_code == 401


def test_login_validation_does_not_echo_invalid_password(client, credentials):
    response = client.post(
        LOGIN_PATH, json={**credentials, "password": {"invalid": credentials["password"]}}
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "password"]
    assert credentials["password"] not in response.text
    assert '"input"' not in response.text


def test_authentication_requires_configured_secret(monkeypatch, credentials):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    with TestClient(create_app(Settings(_env_file=None, app_environment="production"))) as client:
        assert client.get("/api/health").status_code == 200
        login = client.post(LOGIN_PATH, json=credentials)
        assert login.status_code == 503
        assert "access_token" not in login.json()
        assert client.get(ME_PATH, headers=bearer("unconfigured")).status_code == 503
        assert client.get(ME_PATH).status_code == 401


def test_rejects_short_secret_without_exposing_it(monkeypatch):
    short_key = token_urlsafe(8)
    monkeypatch.setenv("JWT_SECRET_KEY", short_key)

    with pytest.raises(ValidationError, match="al menos 32 bytes") as error:
        Settings(_env_file=None)

    assert short_key not in str(error.value)


def test_authentication_in_production_with_swagger_and_cors(auth_config, credentials, registered_user):
    config = auth_config.model_copy(update={"app_environment": "production"})
    with TestClient(create_app(config)) as client:
        token = client.post(LOGIN_PATH, json=credentials)
        assert token.status_code == 200
        assert client.get(ME_PATH, headers=bearer(token.json()["access_token"])).json() == registered_user
        spec = client.get("/openapi.json").json()
        assert client.get("/docs").status_code == 200
        assert "/api/v1/auth/register" not in spec["paths"]
        assert spec["paths"][ME_PATH]["get"]["security"] == [{"BearerAuth": []}]
        assert "security" not in spec["paths"][LOGIN_PATH]["post"]
        assert spec["components"]["securitySchemes"]["BearerAuth"]["bearerFormat"] == "JWT"
        for path, method, header in [(LOGIN_PATH, "POST", "Content-Type"), (ME_PATH, "GET", "Authorization")]:
            preflight = client.options(path, headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": method,
                "Access-Control-Request-Headers": header,
            })
            assert preflight.status_code == 200
            assert preflight.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"
