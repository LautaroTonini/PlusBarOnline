from datetime import datetime, timedelta, timezone
from decimal import Decimal
from secrets import token_urlsafe
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.config import Settings
from app.main import create_app
from app.models import User


def register_account(client, email):
    credentials = {"email": email, "password": token_urlsafe(24) + "Aa!"}
    created = client.post("/api/v1/auth/register", json={
        **credentials, "first_name": "María", "last_name": "Paz", "birth_date": "1995-08-17",
    })
    assert created.status_code == 201
    signed_in = client.post("/api/v1/auth/login", json=credentials)
    assert signed_in.status_code == 200
    return created.json()["id"], {"Authorization": f"Bearer {signed_in.json()['access_token']}"}


def exercise_commerce(client, engine):
    prefix = "/api/v1"
    admin_id, admin = register_account(client, "operador-integracion@example.com")
    _, customer = register_account(client, "cliente-integracion@example.com")
    _, other = register_account(client, "segunda-cuenta@example.com")
    with Session(engine) as session:
        session.get(User, admin_id).is_admin = True
        session.commit()

    product_data = {
        "name": "Tónica Integración", "category": "Bebidas", "brand": "Control de pruebas",
        "price": "120.00", "stock": 2, "is_alcoholic": False,
    }
    assert client.post(f"{prefix}/admin/products", json=product_data, headers=customer).status_code == 403
    created = client.post(f"{prefix}/admin/products", json=product_data, headers=admin)
    assert created.status_code == 201, created.text
    product_id = created.json()["id"]
    now = datetime.now(timezone.utc)
    promotion = client.post(f"{prefix}/admin/products/{product_id}/promotions", headers=admin, json={
        "discount_percent": 25,
        "starts_at": (now - timedelta(hours=1)).isoformat(),
        "ends_at": (now + timedelta(hours=1)).isoformat(),
    })
    assert promotion.status_code == 201, promotion.text

    products = client.get(f"{prefix}/products", params={"q": "Tónica Integración", "max_price": 100})
    assert products.status_code == 200
    [listed] = products.json()["items"]
    assert listed["id"] == product_id
    assert Decimal(listed["final_price"]) == 90 and listed["available"] is True

    cart_url = f"{prefix}/cart/items"
    checkout_url = f"{prefix}/orders"
    for headers in (customer, other):
        added = client.post(cart_url, json={"product_id": product_id, "quantity": 2}, headers=headers)
        assert added.status_code == 200, added.text
        assert Decimal(added.json()["total"]) == 180

    checkout = {"delivery_method": "pickup", "payment_method": "cash", "idempotency_key": str(uuid4())}
    first = client.post(checkout_url, json=checkout, headers=customer)
    assert first.status_code == 201, first.text
    order = first.json()
    assert Decimal(order["total"]) == 180
    assert order["payment_status"] == "pending"
    repeated = client.post(checkout_url, json=checkout, headers=customer)
    assert repeated.status_code == 201 and repeated.json()["id"] == order["id"]
    sold_out = client.post(checkout_url, json={**checkout, "idempotency_key": str(uuid4())}, headers=other)
    assert sold_out.status_code == 409

    order_id = order["id"]
    assert client.get(f"{checkout_url}/{order_id}", headers=other).status_code == 404
    assert client.get(f"{prefix}/admin/orders", headers=customer).status_code == 403
    invalid = client.patch(f"{prefix}/admin/orders/{order_id}/status", json={"status": "shipped"}, headers=admin)
    assert invalid.status_code == 409
    cancelled = client.patch(f"{prefix}/admin/orders/{order_id}/status", json={"status": "cancelled"}, headers=admin)
    assert cancelled.status_code == 200, cancelled.text
    assert client.get(f"{checkout_url}/{order_id}", headers=customer).json()["status"] == "cancelled"
    assert client.get(f"{prefix}/products", params={"q": "Tónica Integración"}).json()["items"][0]["available"] is True
    return product_id


def test_catalog_promotions_checkout_inventory_and_permissions(api_engine):
    settings = Settings(_env_file=None, app_environment="development", jwt_secret_key=token_urlsafe(48))
    with TestClient(create_app(settings)) as client:
        exercise_commerce(client, api_engine)
