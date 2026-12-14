from datetime import datetime, timedelta, timezone
from decimal import Decimal
from secrets import token_urlsafe

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.admin_role import set_admin_role
from app.config import Settings
from app.main import create_app
from app.models import User
from app.schemas.product_admin import MAX_STOCK
from app.services.pricing import active_discounts, discounted_price


PRODUCTS = "/api/v1/admin/products"
PRODUCT = {
    "name": "Agua tónica",
    "brand": "Marca de prueba",
    "category": "Bebidas",
    "price": "95.55",
    "is_alcoholic": False,
    "stock": 12,
}


def register(client: TestClient, email: str, **extra):
    password = token_urlsafe(24) + "Aa!"
    created = client.post("/api/v1/auth/register", json={
        "email": email, "password": password, "first_name": "Elena",
        "last_name": "Díaz", "birth_date": "1990-02-01", **extra,
    })
    assert created.status_code == 201
    login = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200
    return {"Authorization": f"Bearer {login.json()['access_token']}"}, created.json()["id"]


@pytest.fixture
def authenticated_admin_client(api_engine):
    config = Settings(
        _env_file=None, app_environment="development", jwt_secret_key=token_urlsafe(48)
    )
    with TestClient(create_app(config)) as client:
        admin_headers, admin_id = register(client, "admin@example.com")
        customer_headers, customer_id = register(client, "cliente@example.com", is_admin=True)
        with Session(api_engine) as session:
            assert set_admin_role(session, "admin@example.com", enabled=True)
            assert session.get(User, customer_id).is_admin is False
        yield client, admin_headers, customer_headers, admin_id


def test_all_product_administration_endpoints_require_a_current_admin(authenticated_admin_client, api_engine):
    client, admin, customer, admin_id = authenticated_admin_client
    routes = [
        ("GET", "", None), ("POST", "", PRODUCT), ("PUT", "/1", {}),
        ("PUT", "/1/status", {"is_active": False}),
        ("POST", "/1/stock-adjustments", {"delta": 1}),
        ("GET", "/1/promotions", None), ("POST", "/1/promotions", {}), ("PUT", "/1/promotions/1", {}),
    ]
    for method, path, body in routes:
        assert client.request(method, PRODUCTS + path, json=body).status_code == 401
        assert client.request(method, PRODUCTS + path, json=body, headers=customer).status_code == 403

    assert client.get("/api/v1/auth/me", headers=admin).json()["is_admin"] is True
    assert client.get("/api/v1/auth/me", headers=customer).json()["is_admin"] is False
    assert client.get(PRODUCTS, headers=admin).status_code == 200
    with Session(api_engine) as session:
        assert set_admin_role(session, "admin@example.com", enabled=False)
        assert session.get(User, admin_id).is_admin is False
    assert client.get(PRODUCTS, headers=admin).status_code == 403


def test_product_changes_and_stock_adjustments_are_independent(authenticated_admin_client):
    client, admin, _, _ = authenticated_admin_client
    created = client.post(PRODUCTS, json=PRODUCT, headers=admin)
    assert created.status_code == 201, created.text
    product_path = f"{PRODUCTS}/{created.json()['id']}"
    assert client.post(f"{product_path}/stock-adjustments", json={"delta": 3}, headers=admin).json()["stock"] == 15
    assert client.post(f"{product_path}/stock-adjustments", json={"delta": -2}, headers=admin).json()["stock"] == 13

    metadata = {key: value for key, value in PRODUCT.items() if key != "stock"}
    metadata.update(price="110.10", description="Sin alcohol", image_url="https://example.test/tonica.png")
    assert client.put(product_path, json={**metadata, "stock": 0}, headers=admin).status_code == 422
    updated = client.put(product_path, json=metadata, headers=admin)
    assert updated.status_code == 200, updated.text
    assert updated.json()["stock"] == 13
    assert updated.json()["price"] == "110.10"
    assert updated.json()["image_url"] == "https://example.test/tonica.png"
    assert client.put(f"{product_path}/status", json={"is_active": False}, headers=admin).json()["is_active"] is False
    assert client.get(PRODUCTS, headers=admin).json()["items"][0]["is_active"] is False
    assert client.put(f"{product_path}/status", json={"is_active": True}, headers=admin).json()["is_active"] is True

    for delta in (0, 0.5, "1", MAX_STOCK + 1):
        assert client.post(f"{product_path}/stock-adjustments", json={"delta": delta}, headers=admin).status_code == 422
    for delta in (-14, MAX_STOCK):
        assert client.post(f"{product_path}/stock-adjustments", json={"delta": delta}, headers=admin).status_code == 409
    assert client.get(PRODUCTS, headers=admin).json()["items"][0]["stock"] == 13
    assert client.post(f"{PRODUCTS}/1234/stock-adjustments", json={"delta": 1}, headers=admin).status_code == 404


def test_product_input_and_promotion_validity(authenticated_admin_client, api_engine):
    client, admin, _, _ = authenticated_admin_client
    for invalid in (
        {"price": "-0.01"}, {"price": "0.001"}, {"stock": -1},
        {"image_url": "file:///tmp/local.png"}, {"image_url": "https://user@example.test/image.png"},
        {"brand": "   "}, {"is_admin": True},
    ):
        assert client.post(PRODUCTS, json={**PRODUCT, **invalid}, headers=admin).status_code == 422

    created = client.post(PRODUCTS, json=PRODUCT, headers=admin)
    product_id = created.json()["id"]
    now = datetime.now(timezone.utc).replace(microsecond=0)
    endpoint = f"{PRODUCTS}/{product_id}/promotions"
    promotion = {
        "discount_percent": 20, "starts_at": (now - timedelta(hours=1)).isoformat(),
        "ends_at": (now + timedelta(hours=1)).isoformat(),
    }
    for invalid in (
        {"discount_percent": 0}, {"discount_percent": 101}, {"discount_percent": 12.5},
        {"starts_at": promotion["ends_at"]}, {"starts_at": now.replace(tzinfo=None).isoformat()},
        {"ends_at": (now - timedelta(hours=1) + timedelta(microseconds=1)).isoformat()},
    ):
        rejected = client.post(endpoint, json={**promotion, **invalid}, headers=admin)
        assert rejected.status_code == 422, rejected.text
    saved = client.post(endpoint, json=promotion, headers=admin)
    assert saved.status_code == 201, saved.text
    assert saved.json()["starts_at"].endswith("+00:00")
    assert client.get(endpoint, headers=admin).json() == [saved.json()]
    assert client.post(f"{PRODUCTS}/1234/promotions", json=promotion, headers=admin).status_code == 404
    with Session(api_engine) as session:
        discount = active_discounts(session, [product_id])[product_id]
        assert discount == 20
        assert discounted_price(Decimal(created.json()["price"]), discount) == Decimal("76.44")


def test_update_promotion_requires_the_owning_product_and_a_valid_period(authenticated_admin_client):
    client, admin, _, _ = authenticated_admin_client
    first = client.post(PRODUCTS, json=PRODUCT, headers=admin).json()["id"]
    second = client.post(PRODUCTS, json=PRODUCT, headers=admin).json()["id"]
    now = datetime.now(timezone.utc).replace(microsecond=0)
    initial = {
        "discount_percent": 20, "starts_at": (now - timedelta(hours=1)).isoformat(),
        "ends_at": (now + timedelta(hours=1)).isoformat(),
    }
    endpoint = f"{PRODUCTS}/{first}/promotions"
    promotion = client.post(endpoint, json=initial, headers=admin).json()
    promotion_id = promotion["id"]
    update = {**initial, "discount_percent": 35, "ends_at": (now + timedelta(days=1)).isoformat()}

    assert client.put(f"{PRODUCTS}/{second}/promotions/{promotion_id}", json=update, headers=admin).status_code == 404
    assert client.put(f"{endpoint}/{promotion_id}", json={**update, "discount_percent": 0}, headers=admin).status_code == 422
    assert client.get(endpoint, headers=admin).json() == [promotion]

    saved = client.put(f"{endpoint}/{promotion_id}", json=update, headers=admin)
    assert saved.status_code == 200, saved.text
    assert saved.json() == {"id": promotion_id, "product_id": first, **update}
    assert client.get(endpoint, headers=admin).json() == [saved.json()]
