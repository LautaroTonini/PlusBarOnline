from datetime import date
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from argon2 import PasswordHasher
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app import database
from app.config import Settings
from app.main import create_app
from app.models import User
from app.repositories.users import UserRepository
from app.services import registration


REGISTER_PATH = "/api/v1/auth/register"


@pytest.fixture
def registration_engine(monkeypatch):
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    monkeypatch.setattr(database, "engine", engine)
    config = Config(Path(__file__).resolve().parents[1] / "alembic.ini")
    try:
        command.upgrade(config, "head")
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(registration_engine):
    with TestClient(create_app(Settings(app_environment="development"))) as client:
        yield client


@pytest.fixture
def registration_data():
    return {
        "first_name": "  Inés ",
        "last_name": " Pérez  ",
        "email": "  Ines@EXAMPLE.COM  ",
        "password": "  lápiz descansa bajo el árbol  ",
        "birth_date": "1996-05-20",
    }


@pytest.fixture
def registration_date(monkeypatch):
    class FixedDate(date):
        @classmethod
        def today(cls):
            return date(2026, 12, 14)

    monkeypatch.setattr(registration, "date", FixedDate)


def test_registers_user_on_their_eighteenth_birthday(
    client, registration_engine, registration_data, registration_date
):
    registration_data["birth_date"] = "2008-12-14"

    response = client.post(REGISTER_PATH, json=registration_data)

    assert response.status_code == 201
    assert response.json()["birth_date"] == "2008-12-14"
    with Session(registration_engine) as session:
        user = session.get(User, response.json()["id"])
        assert user.birth_date == date(2008, 12, 14)


@pytest.mark.parametrize(
    ("birth_date", "message"),
    [
        ("2008-12-15", "Debes tener al menos 18 años para registrarte"),
        ("2026-12-15", "La fecha de nacimiento no puede ser futura"),
    ],
)
def test_rejects_ineligible_birth_dates_without_persisting_users(
    client, registration_engine, registration_data, registration_date, birth_date, message
):
    registration_data["birth_date"] = birth_date

    response = client.post(REGISTER_PATH, json=registration_data)

    assert response.status_code == 422
    assert response.json() == {
        "detail": [{"loc": ["body", "birth_date"], "msg": message, "type": "value_error"}]
    }
    with Session(registration_engine) as session:
        assert session.scalar(select(func.count()).select_from(User)) == 0


def test_registers_user_with_normalized_email_and_argon2id(client, registration_engine, registration_data):
    response = client.post(REGISTER_PATH, json=registration_data)

    assert response.status_code == 201
    data = response.json()
    assert set(data) == {
        "id", "first_name", "last_name", "email", "birth_date", "is_active", "created_at", "updated_at"
    }
    assert data["first_name"] == "Inés"
    assert data["last_name"] == "Pérez"
    assert data["email"] == "ines@example.com"
    assert data["birth_date"] == registration_data["birth_date"]
    assert data["is_active"] is True

    with Session(registration_engine) as session:
        user = session.get(User, data["id"])
        assert user.email == "ines@example.com"
        assert user.birth_date == date(1996, 5, 20)
        assert user.password_hash.startswith("$argon2id$")
        assert PasswordHasher().verify(user.password_hash, registration_data["password"])
        assert user.password_hash not in response.text


def test_rejects_same_normalized_email(client, registration_engine, registration_data):
    assert client.post(REGISTER_PATH, json=registration_data).status_code == 201
    registration_data["email"] = "INES@example.COM"

    response = client.post(REGISTER_PATH, json=registration_data)

    assert response.status_code == 409
    assert response.json() == {"detail": "El correo electrónico ya está registrado"}
    with Session(registration_engine) as session:
        assert session.scalar(select(func.count()).select_from(User)) == 1


def test_handles_unique_constraint_if_email_lookup_misses_duplicate(
    client, registration_engine, registration_data, monkeypatch
):
    assert client.post(REGISTER_PATH, json=registration_data).status_code == 201
    original_email_exists = UserRepository.email_exists
    lookups = 0

    def miss_first_lookup(repository, email):
        nonlocal lookups
        lookups += 1
        return False if lookups == 1 else original_email_exists(repository, email)

    monkeypatch.setattr(UserRepository, "email_exists", miss_first_lookup)
    assert client.post(REGISTER_PATH, json=registration_data).status_code == 409
    assert lookups == 2

    registration_data["email"] = "ana@example.com"
    assert client.post(REGISTER_PATH, json=registration_data).status_code == 201
    with Session(registration_engine) as session:
        assert session.scalar(select(func.count()).select_from(User)) == 2


@pytest.mark.parametrize("field", ["first_name", "last_name", "email", "password", "birth_date"])
def test_requires_each_registration_field(client, registration_data, field):
    password = registration_data["password"]
    del registration_data[field]

    response = client.post(REGISTER_PATH, json=registration_data)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]
    assert password not in response.text
    assert '"input"' not in response.text


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("first_name", "   "),
        ("last_name", "x" * 101),
        ("email", "no-es-un-correo"),
        ("email", "Inés <ines@example.com>"),
        ("password", "corta-secreta"),
        ("password", " " * 15),
        ("password", "a" * 15),
        ("password", "larga" * 26),
        ("password", {"invalid": "contraseña-dentro-de-un-objeto"}),
        ("birth_date", "1996-02-30"),
        ("birth_date", "0999-12-31"),
        ("birth_date", 0),
    ],
)
def test_rejects_invalid_values_without_echoing_input(client, registration_data, field, value):
    registration_data[field] = value

    response = client.post(REGISTER_PATH, json=registration_data)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]
    assert set(response.json()["detail"][0]) == {"loc", "msg", "type"}
    assert "corta-secreta" not in response.text
    assert "contraseña-dentro-de-un-objeto" not in response.text


def test_invalid_request_body_does_not_echo_password(client):
    response = client.post(REGISTER_PATH, json=[{"password": "contraseña-en-cuerpo-inválido"}])

    assert response.status_code == 422
    assert "contraseña-en-cuerpo-inválido" not in response.text
    assert '"input"' not in response.text


def test_registration_is_disabled_by_default_and_excluded_from_production_swagger(monkeypatch):
    monkeypatch.delenv("APP_ENVIRONMENT", raising=False)
    assert Settings(_env_file=None).app_environment == "production"
    with TestClient(create_app(Settings(app_environment="production"))) as client:
        assert client.post(REGISTER_PATH, json={}).status_code == 404
        assert REGISTER_PATH not in client.get("/openapi.json").json()["paths"]
        assert client.get("/api/health").status_code == 200


def test_registration_openapi_describes_success_and_errors(client):
    spec = client.get("/openapi.json").json()
    register = spec["paths"][REGISTER_PATH]["post"]
    schemas = spec["components"]["schemas"]

    assert set(register["responses"]) == {"201", "409", "422"}
    assert "menor de 18 años" in register["responses"]["422"]["description"]
    assert schemas["RegistrationRequest"]["properties"]["password"]["writeOnly"] is True
    assert "password" not in schemas["RegistrationResponse"]["properties"]
    assert "password_hash" not in schemas["RegistrationResponse"]["properties"]
    assert client.get("/docs").status_code == 200
