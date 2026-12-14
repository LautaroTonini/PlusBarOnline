import asyncio
import json
from datetime import date, timedelta
from decimal import Decimal

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.api import chat
from app.config import Settings
from app.main import create_app
from app.models import Product, Promotion, User
from app.services.chat_provider import ProviderSelection, ProviderUnavailable, select_references
from app.services.pricing import utc_now
from app.services.tokens import create_access_token


PATH = "/api/v1/chat/messages"
JWT_FOR_TEST = "test-only-key-for-chat-not-a-production-secret"


@pytest.fixture
def catalog(api_engine):
    with Session(api_engine) as session:
        products = [
            Product(name="Tónica de lima", brand="Plus", category="Tónicas", description="Bebida cítrica",
                    price=Decimal("125.00"), stock=2, is_active=True, is_alcoholic=False),
            Product(name="Gin cítrico", brand="Bar", category="Destilados", price=Decimal("350.00"),
                    stock=2, is_active=True, is_alcoholic=True),
            Product(name="Tónica agotada", brand="Plus", category="Tónicas", price=Decimal("50"),
                    stock=0, is_active=True, is_alcoholic=False),
            Product(name="Tónica desactivada", brand="Plus", category="Tónicas", price=Decimal("40"),
                    stock=5, is_active=False, is_alcoholic=False),
        ]
        session.add_all(products)
        session.flush()
        now = utc_now()
        session.add(Promotion(product_id=products[0].id, discount_percent=20,
                              starts_at=now - timedelta(days=1), ends_at=now + timedelta(days=1)))
        session.add(Promotion(product_id=products[0].id, discount_percent=50,
                              starts_at=now + timedelta(days=1), ends_at=now + timedelta(days=2)))
        ids = [item.id for item in products]
        session.commit()
    return ids


def settings(**values):
    return Settings(_env_file=None, jwt_secret_key=JWT_FOR_TEST, **values)


def provider_settings():
    return settings(chat_provider_url="https://provider.example/v1/chat/completions",
                    chat_provider_api_key="test-injected", chat_provider_model="test-model")


def auth_header(engine, born, *, active=True):
    with Session(engine) as session:
        user = User(
            first_name="Cliente", last_name="Prueba", email=f"chat{born.year}{active}@example.org",
            birth_date=born, password_hash="unused", is_active=active,
        )
        session.add(user)
        session.flush()
        user_id = user.id
        session.commit()
    token = create_access_token(user_id, JWT_FOR_TEST, timedelta(minutes=5))
    return {"Authorization": f"Bearer {token}"}


def test_verified_active_catalog_price_and_conversation_context(api_engine, catalog):
    with TestClient(create_app(settings())) as client:
        result = client.post(PATH, json={
            "message": "¿Cuánto cuesta esa?", "recent_questions": ["¿Tónica de lima?"],
        })
    assert result.status_code == 200
    [product] = result.json()["products"]
    assert product["id"] == catalog[0]
    assert product["description"] == "Bebida cítrica"
    assert product["price"] == "100.00"
    assert product["discount_percent"] == 20


def test_guest_minor_and_adult_have_different_verified_access(api_engine, catalog):
    adult = auth_header(api_engine, date(1990, 1, 1))
    minor = auth_header(api_engine, date.today())
    inactive = auth_header(api_engine, date(1990, 1, 1), active=False)
    with TestClient(create_app(settings())) as client:
        for headers in ({}, minor):
            body = client.post(PATH, json={"message": "Gin"}, headers=headers).json()
            assert all(not item["is_alcoholic"] for item in body["products"] + body["recipes"])
            assert "Gin cítrico" not in str(body)
        response = client.post(PATH, json={"message": "precio gin"}, headers=adult)
        assert [item["id"] for item in response.json()["products"]] == [catalog[1]]
        response = client.post(PATH, json={"message": "receta de mojito sin alcohol"}, headers=adult)
        assert response.status_code == 200
        assert response.json()["recipes"][0]["name"] == "Mojito sin alcohol"
        assert all(not item["is_alcoholic"] for item in response.json()["recipes"] + response.json()["products"])
        assert client.post(PATH, json={"message": "Gin"}, headers=inactive).status_code == 401
        assert client.post(PATH, json={"message": "Gin"}, headers={"Authorization": "Bearer malformed"}).status_code == 401


def test_recipes_work_without_provider_and_discourage_excess(api_engine):
    with TestClient(create_app(settings())) as client:
        reply = client.post(PATH, json={"message": "receta de limonada"}).json()
        assert reply["recipes"][0]["ingredients"]
        assert reply["recipes"][0]["name"] == "Limonada con menta"
        assert reply["products"] == []
        risk = client.post(PATH, json={"message": "cómo emborracharme"}).json()
        assert "consumo excesivo" in risk["answer"]
        assert all(not item["is_alcoholic"] for item in risk["recipes"])


def test_request_schema_rate_limit_and_openapi(api_engine):
    with TestClient(create_app(settings(chat_rate_limit_per_minute=4))) as client:
        security = client.get("/openapi.json").json()["paths"][PATH]["post"]["security"]
        assert {} in security
        assert {"BearerAuth": []} in security
        rejected = client.post(PATH, json={"message": "   ", "secret": "ignore"})
        assert rejected.status_code == 422
        assert "secret" not in rejected.text
        assert client.post(PATH, json={"message": "lima", "recent_questions": ["lima"] * 5}).status_code == 422
        assert client.post(PATH, content="x" * 16_385).status_code == 413
        assert client.post(PATH, json={"message": "hola"}).status_code == 200
        exhausted = client.post(PATH, json={"message": "hola"})
        assert exhausted.status_code == 429
        assert int(exhausted.headers["Retry-After"]) >= 1


def test_provider_selection_cannot_mention_outside_candidates_or_stale_stock(api_engine, catalog, monkeypatch):
    async def provider(config, payload):
        assert catalog[1] not in payload["products"]
        with Session(api_engine) as session:
            session.get(Product, catalog[0]).stock = 0
            session.commit()
        return ProviderSelection(product_ids=[catalog[0], catalog[1], 999999], recipe_ids=["mojito"])

    monkeypatch.setattr(chat, "select_references", provider)
    with TestClient(create_app(provider_settings())) as client:
        response = client.post(PATH, json={"message": "precio de tónica"})
    assert response.status_code == 200
    assert response.json()["products"] == []
    assert response.json()["recipes"] == []


def test_provider_timeout_degrades_to_verified_catalog(api_engine, catalog, monkeypatch):
    async def unavailable(config, payload):
        raise ProviderUnavailable

    monkeypatch.setattr(chat, "select_references", unavailable)
    with TestClient(create_app(provider_settings())) as client:
        response = client.post(PATH, json={"message": "precio de tónica"})
    assert response.status_code == 200
    assert response.json()["provider_unavailable"] is True
    assert [item["id"] for item in response.json()["products"]] == [catalog[0]]


@pytest.mark.parametrize("failure", ["redirect", "invalid", "oversized", "timeout"])
def test_provider_transport_bounds_failures_without_external_network(failure):
    async def response(request):
        if failure == "redirect":
            return httpx.Response(302, headers={"Location": "https://different.example/"})
        if failure == "invalid":
            return httpx.Response(200, json={"choices": [{"message": {"content": "texto no permitido"}}]})
        if failure == "timeout":
            raise httpx.ReadTimeout("test")
        return httpx.Response(200, content=b"x" * 65_537)

    with pytest.raises(ProviderUnavailable):
        asyncio.run(select_references(provider_settings(), {}, httpx.MockTransport(response)))


def test_provider_uses_server_key_and_returns_only_structured_references():
    def response(request):
        assert request.headers["Authorization"] == "Bearer test-injected"
        message = json.loads(request.content)["messages"][1]["content"]
        assert "limonada-menta" in message
        assert "test-injected" not in message
        return httpx.Response(200, json={"choices": [{"message": {
            "content": '{"recipe_ids":["limonada-menta"],"product_ids":[]}',
        }}]})

    selected = asyncio.run(select_references(
        provider_settings(), {"recipes": {"limonada-menta": "Limonada"}}, httpx.MockTransport(response),
    ))
    assert selected.recipe_ids == ["limonada-menta"]
