from datetime import date, timedelta
from decimal import Decimal
from secrets import token_urlsafe
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import Settings
from app.main import create_app
from app.models import Address, CartItem, Order, Product, Promotion, User
from app.services.orders import MAX_STOCK
from app.services.pricing import utc_now
from app.services.tokens import create_access_token


CART = "/api/v1/cart"
ORDERS = "/api/v1/orders"
ADMIN_ORDERS = "/api/v1/admin/orders"


@pytest.fixture
def shop(api_engine):
    token_key = token_urlsafe(48)
    with Session(api_engine) as session:
        customer = User(first_name="Ana", last_name="Prueba", email="ana@example.test",
                        password_hash="hash", birth_date=date(1990, 5, 22))
        stranger = User(first_name="Leo", last_name="Prueba", email="leo@example.test",
                        password_hash="hash", birth_date=date(1991, 5, 22))
        admin = User(first_name="Operador", last_name="Prueba", email="operador@example.test",
                     password_hash="hash", birth_date=date(1990, 5, 22), is_admin=True)
        product = Product(name="Producto de prueba", brand="Marca de prueba", category="Prueba",
                          price=Decimal("10.05"), stock=5, is_active=True)
        session.add_all([customer, stranger, admin, product])
        session.flush()
        address = Address(user_id=customer.id, label="Casa", street="Calle de prueba", number="42",
                          city="Córdoba", province="Córdoba", postal_code="5000", country="Argentina")
        now = utc_now()
        session.add_all([
            address,
            Promotion(product_id=product.id, discount_percent=10,
                      starts_at=now - timedelta(hours=1), ends_at=now + timedelta(hours=1)),
            Promotion(product_id=product.id, discount_percent=5,
                      starts_at=now - timedelta(hours=1), ends_at=now + timedelta(hours=1)),
            Promotion(product_id=product.id, discount_percent=100,
                      starts_at=now - timedelta(hours=2), ends_at=now - timedelta(hours=1)),
        ])
        session.flush()
        ids = {"customer": customer.id, "stranger": stranger.id, "admin": admin.id,
               "product": product.id, "address": address.id}
        session.commit()

    config = Settings(_env_file=None, app_environment="development", jwt_secret_key=token_key)
    headers = {
        role: {"Authorization": f"Bearer {create_access_token(ids[role], token_key, timedelta(hours=1))}"}
        for role in ("customer", "stranger", "admin")
    }
    with TestClient(create_app(config)) as client:
        yield client, ids, headers


def checkout_data(**changes):
    return {"delivery_method": "pickup", "payment_method": "cash", "idempotency_key": str(uuid4()), **changes}


def put_product(shop, quantity=2, role="customer"):
    client, ids, headers = shop
    return client.put(f"{CART}/items/{ids['product']}", json={"quantity": quantity}, headers=headers[role])


def test_cart_is_private_and_quantities_are_validated(shop):
    client, ids, headers = shop
    assert client.get(CART).status_code == 401
    product_id = ids["product"]
    item_url = f"{CART}/items/{product_id}"
    result = client.post(f"{CART}/items", json={"product_id": product_id, "quantity": 1}, headers=headers["customer"])
    assert result.json()["total"] == "9.05"
    increment = client.post(f"{CART}/items", json={"product_id": product_id, "quantity": 1}, headers=headers["customer"])
    assert increment.json()["items"][0]["quantity"] == 2
    assert client.get(CART, headers=headers["stranger"]).json()["items"] == []
    assert client.put(item_url, json={"quantity": -1}, headers=headers["customer"]).status_code == 422
    assert client.put(item_url, json={"quantity": 6}, headers=headers["customer"]).status_code == 409
    assert put_product(shop, quantity=3).json()["items"][0]["quantity"] == 3
    assert client.delete(item_url, headers=headers["customer"]).json()["items"] == []


def test_checkout_reprices_replays_safely_and_preserves_order_snapshot(shop, api_engine, monkeypatch):
    client, ids, headers = shop
    creation_time = utc_now().replace(microsecond=123456)
    monkeypatch.setattr("app.services.orders.utc_now", lambda: creation_time)
    assert put_product(shop).status_code == 200
    with Session(api_engine) as session:
        session.get(Product, ids["product"]).price = Decimal("20.00")
        session.commit()
    body = checkout_data(delivery_method="shipping", address_id=ids["address"], payment_method="bank_transfer")
    assert client.post(ORDERS, json={**body, "total": 1}, headers=headers["customer"]).status_code == 422
    response = client.post(ORDERS, json=body, headers=headers["customer"])
    assert response.status_code == 201
    order = response.json()
    assert (order["subtotal"], order["discount"], order["total"]) == ("40.00", "4.00", "36.00")
    assert order["payment_method"] == "bank_transfer"
    assert order["payment_status"] == "pending"
    assert order["status"] == "pending"
    assert order["created_at"] == creation_time.replace(microsecond=0).isoformat()
    assert order["delivery_address"]["number"] == "42"
    assert "user_id" not in order and "idempotency_key" not in order
    assert client.get(CART, headers=headers["customer"]).json()["items"] == []
    assert client.post(ORDERS, json=body, headers=headers["customer"]).json() == order
    assert client.post(ORDERS, json={**body, "payment_method": "cash"}, headers=headers["customer"]).status_code == 409
    assert client.post(ORDERS, json=checkout_data(), headers=headers["customer"]).status_code == 409
    with Session(api_engine) as session:
        session.get(Product, ids["product"]).price = Decimal("100.00")
        session.get(Address, ids["address"]).number = "99"
        assert session.get(Product, ids["product"]).stock == 3
        assert session.scalar(select(func.count()).select_from(Order)) == 1
        assert session.scalar(select(func.count()).select_from(CartItem)) == 0
        session.commit()
    assert client.get(f"{ORDERS}/{order['id']}", headers=headers["customer"]).json() == order
    assert client.get(f"{ORDERS}/{order['id']}", headers=headers["stranger"]).status_code == 404
    assert client.get(ORDERS, headers=headers["stranger"]).json() == []
    assert client.get(ADMIN_ORDERS, headers=headers["customer"]).status_code == 403


def test_invalid_address_age_or_stock_prevent_all_checkout_writes(shop, api_engine):
    client, ids, headers = shop
    assert put_product(shop, role="stranger").status_code == 200
    own_cart = put_product(shop)
    assert own_cart.json()["can_checkout"] is True
    delivery = checkout_data(delivery_method="shipping", address_id=ids["address"])
    assert client.post(ORDERS, json=delivery, headers=headers["stranger"]).status_code == 404
    assert client.post(ORDERS, json={**delivery, "address_id": None}, headers=headers["customer"]).status_code == 422
    with Session(api_engine) as session:
        session.get(User, ids["customer"]).birth_date = date.today()
        session.commit()
    assert client.post(ORDERS, json=delivery, headers=headers["customer"]).status_code == 422
    with Session(api_engine) as session:
        session.get(User, ids["customer"]).birth_date = date(1990, 5, 22)
        session.get(Product, ids["product"]).stock = 1
        session.commit()
    assert client.get(CART, headers=headers["customer"]).json()["can_checkout"] is False
    assert client.post(ORDERS, json=delivery, headers=headers["customer"]).status_code == 409
    with Session(api_engine) as session:
        assert session.get(Product, ids["product"]).stock == 1
        assert session.scalar(select(func.count()).select_from(Order)) == 0
        assert session.get(CartItem, (ids["customer"], ids["product"])).quantity == 2


def test_admin_enforces_pickup_state_sequence(shop):
    client, ids, headers = shop
    assert put_product(shop).status_code == 200
    order = client.post(ORDERS, json=checkout_data(), headers=headers["customer"]).json()
    url = f"{ADMIN_ORDERS}/{order['id']}/status"
    assert client.patch(url, json={"status": "preparing"}, headers=headers["customer"]).status_code == 403
    assert client.patch(url, json={"status": "completed"}, headers=headers["admin"]).status_code == 409
    preparing = client.patch(url, json={"status": "preparing"}, headers=headers["admin"])
    assert preparing.json()["allowed_statuses"] == ["ready_for_pickup", "cancelled"]
    assert preparing.json()["user_id"] == ids["customer"]
    assert client.patch(url, json={"status": "shipped"}, headers=headers["admin"]).status_code == 409
    assert client.patch(url, json={"status": "ready_for_pickup"}, headers=headers["admin"]).status_code == 200
    assert client.patch(url, json={"status": "completed"}, headers=headers["admin"]).status_code == 200
    assert client.patch(url, json={"status": "cancelled"}, headers=headers["admin"]).status_code == 409
    assert client.get(f"{ORDERS}/{order['id']}", headers=headers["customer"]).json()["status"] == "completed"


def test_cancel_restores_stock_once_and_rejects_overflow_before_any_change(shop, api_engine):
    client, ids, headers = shop
    assert put_product(shop).status_code == 200
    data = checkout_data(delivery_method="shipping", address_id=ids["address"], payment_method="card")
    order = client.post(ORDERS, json=data, headers=headers["customer"]).json()
    order_id = order["id"]
    url = f"{ADMIN_ORDERS}/{order_id}/status"
    preparing = client.patch(url, json={"status": "preparing"}, headers=headers["admin"])
    assert preparing.json()["allowed_statuses"] == ["shipped", "cancelled"]
    with Session(api_engine) as session:
        session.get(Product, ids["product"]).stock = MAX_STOCK
        session.commit()
    assert client.patch(url, json={"status": "cancelled"}, headers=headers["admin"]).status_code == 409
    with Session(api_engine) as session:
        product = session.get(Product, ids["product"])
        assert product.stock == MAX_STOCK
        assert session.get(Order, order_id).status == "preparing"
        product.stock = 3
        session.commit()
    assert client.patch(url, json={"status": "cancelled"}, headers=headers["admin"]).status_code == 200
    assert client.patch(url, json={"status": "cancelled"}, headers=headers["admin"]).status_code == 409
    with Session(api_engine) as session:
        assert session.get(Product, ids["product"]).stock == 5
        assert session.get(Order, order_id).status == "cancelled"
