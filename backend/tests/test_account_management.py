from datetime import date, timedelta
from secrets import token_urlsafe

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.config import Settings
from app.main import create_app
from app.models import Address, User


PROFILE = "/api/v1/auth/me"
ADDRESSES = "/api/v1/users/me/addresses"
ADDRESS = {
    "label": "Casa", "street": "San Martín", "number": "123", "unit": "2 A",
    "city": "Córdoba", "province": "Córdoba", "postal_code": "X5000", "country": "Argentina",
}


@pytest.fixture
def client(api_engine):
    config = Settings(_env_file=None, app_environment="production", registration_enabled=True,
                      jwt_secret_key=token_urlsafe(48))
    with TestClient(create_app(config)) as client:
        yield client


def register_and_login(client, email):
    personal = {"first_name": "Inés", "last_name": "Pérez", "email": email, "birth_date": "1996-05-20"}
    password = f"Ax!{token_urlsafe(24)}"
    created = client.post("/api/v1/auth/register", json={**personal, "password": password})
    assert created.status_code == 201
    login = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200
    return created.json()["id"], personal, {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_updates_only_the_authenticated_users_personal_data(client, api_engine):
    user_id, data, headers = register_and_login(client, "ines@example.com")
    other_id, other, other_headers = register_and_login(client, "otra@example.com")
    response = client.put(PROFILE, json={**data, "first_name": " Irene ", "email": " IRENE@EXAMPLE.COM "}, headers=headers)
    assert response.status_code == 200
    assert response.json()["email"] == "irene@example.com"
    assert response.json()["first_name"] == "Irene"
    assert response.json()["id"] == user_id
    assert client.get(PROFILE, headers=other_headers).json()["email"] == other["email"]
    with Session(api_engine) as session:
        assert session.get(User, user_id).email == "irene@example.com"
        assert session.get(User, other_id).email == other["email"]


def test_rejects_invalid_age_duplicate_email_and_administrative_attributes(client):
    _, data, headers = register_and_login(client, "ines@example.com")
    register_and_login(client, "otra@example.com")
    for invalid_date in (date.today(), date.today() + timedelta(days=1)):
        rejected = client.put(PROFILE, json={**data, "birth_date": invalid_date.isoformat()}, headers=headers)
        assert rejected.status_code == 422
        assert rejected.json()["detail"][0]["loc"] == ["body", "birth_date"]
    conflict = client.put(PROFILE, json={**data, "first_name": "Otro", "email": "OTRA@EXAMPLE.COM"}, headers=headers)
    assert conflict.status_code == 409
    rejected = client.put(PROFILE, json={**data, "id": 2, "is_active": False, "password_hash": "fixture"}, headers=headers)
    assert rejected.status_code == 422
    assert "fixture" not in rejected.text
    assert client.put(PROFILE, json=data).status_code == 401
    profile = client.get(PROFILE, headers=headers).json()
    assert {field: profile[field] for field in data} == data
    assert profile["is_active"] is True


def test_address_crud_scopes_every_action_to_the_owner(client, api_engine):
    owner_id, _, owner = register_and_login(client, "ines@example.com")
    _, _, other = register_and_login(client, "otra@example.com")
    created = client.post(ADDRESSES, json=ADDRESS, headers=owner)
    assert created.status_code == 201
    payload = created.json()
    assert set(payload) == {"id", *ADDRESS}
    location = f"{ADDRESSES}/{payload['id']}"
    assert client.get(ADDRESSES, headers=owner).json() == [payload]
    assert client.get(location, headers=owner).json() == payload
    assert client.get(ADDRESSES, headers=other).json() == []
    assert client.get(location, headers=other).status_code == 404
    assert client.put(location, json=ADDRESS, headers=other).status_code == 404
    assert client.delete(location, headers=other).status_code == 404
    assert client.get(ADDRESSES).status_code == 401

    changed = client.put(location, json={**ADDRESS, "number": "456", "unit": None}, headers=owner)
    assert changed.status_code == 200
    assert changed.json()["number"] == "456"
    assert changed.json()["unit"] is None
    assert client.delete(location, headers=owner).status_code == 204
    assert client.get(ADDRESSES, headers=owner).json() == []
    assert client.put(location, json=ADDRESS, headers=owner).status_code == 404
    assert client.delete(location, headers=owner).status_code == 404
    with Session(api_engine) as session:
        row = session.get(Address, payload["id"])
        assert row.user_id == owner_id
        assert row.deleted_at is not None


def test_address_validates_fields_and_rejects_owner_injection(client):
    _, _, owner = register_and_login(client, "ines@example.com")
    rejected = client.post(ADDRESSES, json={**ADDRESS, "street": "   ", "user_id": 2}, headers=owner)
    assert rejected.status_code == 422
    assert {issue["loc"][-1] for issue in rejected.json()["detail"]} == {"street", "user_id"}
    assert client.get(ADDRESSES, headers=owner).json() == []


def test_swagger_documents_protected_account_routes(client):
    paths = client.get("/openapi.json").json()["paths"]
    for path, methods in [(PROFILE, ("get", "put")), (ADDRESSES, ("get", "post")),
                          (f"{ADDRESSES}/{{address_id}}", ("get", "put", "delete"))]:
        for method in methods:
            assert paths[path][method]["security"] == [{"BearerAuth": []}]
