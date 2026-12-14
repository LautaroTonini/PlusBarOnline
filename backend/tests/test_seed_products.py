import json
from collections import Counter
from datetime import timedelta
from decimal import Decimal
from secrets import token_urlsafe
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import Settings
from app.main import create_app
from app.models import User
from app.models.catalog import Product, Promotion
from app.seed_products import DATA_DIR, seed_catalog
from app.services.pricing import discounted_price, utc_now


PRODUCTS_BY_CATEGORY = {
    "Cervezas": 20,
    "Vinos": 20,
    "Whiskies": 15,
    "Vodkas": 10,
    "Gins": 10,
    "Rones": 10,
    "Fernets y aperitivos": 10,
    "Tequilas": 5,
    "Licores": 5,
    "Sin alcohol": 15,
}


@pytest.fixture
def seed_files(tmp_path):
    for filename in ("products.json", "promotions.json"):
        (tmp_path / filename).write_bytes((DATA_DIR / filename).read_bytes())
    return tmp_path


def register_account(client, email):
    credentials = {"email": email, "password": token_urlsafe(24) + "Aa!"}
    created = client.post("/api/v1/auth/register", json={
        **credentials, "first_name": "María", "last_name": "Paz", "birth_date": "1995-08-17",
    })
    assert created.status_code == 201, created.text
    login = client.post("/api/v1/auth/login", json=credentials)
    assert login.status_code == 200, login.text
    return created.json()["id"], {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_seed_inserts_catalog_and_anchors_promotions_to_first_run(api_engine):
    at = utc_now().replace(microsecond=0)
    summary = seed_catalog(api_engine, at=at)
    expected_promotions = json.loads((DATA_DIR / "promotions.json").read_text(encoding="utf-8"))
    assert (summary.products_inserted, summary.products_skipped) == (120, 0)
    assert (summary.promotions_inserted, summary.promotions_skipped) == (len(expected_promotions), 0)

    with Session(api_engine) as session:
        products = list(session.scalars(select(Product)))
        promotions = {promotion.id: promotion for promotion in session.scalars(select(Promotion))}
        assert Counter(product.category for product in products) == PRODUCTS_BY_CATEGORY
        assert all(product.stock >= 0 for product in products)
        assert sum(product.stock == 0 for product in products) == 10
        assert sum(not product.is_active for product in products) == 5
        active_promotions = {p.product_id for p in promotions.values() if p.starts_at <= at < p.ends_at}
        assert len(active_promotions) == 20
        assert any(p.ends_at <= at for p in promotions.values())
        assert any(p.starts_at > at for p in promotions.values())
        product_names = {product.id: product.name for product in products}
        entries = {(product_names[p.product_id], p.discount_percent, p.starts_at, p.ends_at) for p in promotions.values()}
        assert entries == {
            (row["product_name"], row["discount_percent"],
             at + timedelta(days=row["starts_in_days"]), at + timedelta(days=row["ends_in_days"]))
            for row in expected_promotions
        }
        periods = {(p.id, p.starts_at, p.ends_at) for p in promotions.values()}

    repeated = seed_catalog(api_engine, at=at + timedelta(days=180))
    assert (repeated.products_inserted, repeated.products_skipped) == (0, 120)
    assert (repeated.promotions_inserted, repeated.promotions_skipped) == (0, len(promotions))
    with Session(api_engine) as session:
        assert session.scalar(select(func.count()).select_from(Product)) == 120
        assert set(session.execute(select(Promotion.id, Promotion.starts_at, Promotion.ends_at))) == periods


def test_seed_preserves_existing_products_and_subsequent_admin_edits(api_engine):
    original_name = "Quilmes Clásica 473 ml"
    at = utc_now().replace(microsecond=0)
    existing = Product(
        name=original_name, category="Cervezas", brand="Quilmes", description="Ficha propia",
        price=Decimal("212.34"), stock=7, is_active=False, is_alcoholic=True,
    )
    with Session(api_engine) as session:
        session.add(existing)
        session.flush()
        existing_id = existing.id
        session.add(Promotion(
            product_id=existing_id, discount_percent=3,
            starts_at=at - timedelta(days=1), ends_at=at + timedelta(days=1),
        ))
        session.commit()

    summary = seed_catalog(api_engine, at=at)
    assert (summary.products_inserted, summary.products_skipped) == (119, 1)
    assert summary.promotions_skipped == 1
    with Session(api_engine) as session:
        preserved = session.get(Product, existing_id)
        assert preserved.name == original_name
        assert (preserved.price, preserved.stock) == (Decimal("212.34"), 7)
        assert (preserved.description, preserved.is_active) == ("Ficha propia", False)
        own_discounts = list(session.scalars(select(Promotion.discount_percent).where(Promotion.product_id == existing_id)))
        assert own_discounts == [3]
        edited = session.scalar(select(Product).where(Product.name == "Coca-Cola Original 1,5 L"))
        edited_id = edited.id
        original_stock = edited.stock
        placeholder = edited.image_url

    settings = Settings(_env_file=None, app_environment="development", jwt_secret_key=token_urlsafe(48))
    with TestClient(create_app(settings)) as client:
        admin_id, headers = register_account(client, "administrador-catalogo@example.com")
        with Session(api_engine) as session:
            session.get(User, admin_id).is_admin = True
            session.commit()
        product_url = f"/api/v1/admin/products/{edited_id}"
        response = client.put(product_url, json={
            "name": "Cola de la tienda", "description": "Descripción administrada", "category": "Gaseosas",
            "brand": "Marca editada", "price": "4321.00", "image_url": placeholder, "is_alcoholic": False,
        }, headers=headers)
        assert response.status_code == 200, response.text
        assert response.json()["image_url"] == placeholder
        response = client.post(f"{product_url}/stock-adjustments", json={"delta": -original_stock}, headers=headers)
        assert response.status_code == 200, response.text
        response = client.put(f"{product_url}/status", json={"is_active": False}, headers=headers)
        assert response.status_code == 200, response.text

    assert seed_catalog(api_engine).products_inserted == 0
    with Session(api_engine) as session:
        edited = session.get(Product, edited_id)
        assert (edited.name, edited.description) == ("Cola de la tienda", "Descripción administrada")
        assert (edited.brand, edited.category) == ("Marca editada", "Gaseosas")
        assert (edited.price, edited.stock, edited.is_active) == (Decimal("4321.00"), 0, False)
        assert session.scalar(select(func.count()).select_from(Product)) == 120


@pytest.mark.parametrize(("filename", "field", "value"), [
    ("products.json", "stock", -1),
    ("promotions.json", "product_name", "Producto ausente del catálogo"),
])
def test_invalid_catalog_json_is_rejected_before_database_access(api_engine, seed_files, filename, field, value):
    path = seed_files / filename
    rows = json.loads(path.read_text(encoding="utf-8"))
    rows[-1][field] = value
    path.write_text(json.dumps(rows), encoding="utf-8")
    statements = []

    @event.listens_for(api_engine, "before_cursor_execute")
    def record_statement(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    with pytest.raises(ValueError):
        seed_catalog(api_engine, data_dir=seed_files)
    assert statements == []


def test_promotion_failure_rolls_back_products_and_allows_retry(api_engine):
    def fail_promotion_insert(mapper, connection, target):
        raise IntegrityError(None, None, RuntimeError("fallo de inserción simulado"))

    event.listen(Promotion, "before_insert", fail_promotion_insert)
    try:
        with pytest.raises(IntegrityError, match="fallo de inserción simulado"):
            seed_catalog(api_engine)
    finally:
        event.remove(Promotion, "before_insert", fail_promotion_insert)

    with Session(api_engine) as session:
        assert session.scalar(select(func.count()).select_from(Product)) == 0
        assert session.scalar(select(func.count()).select_from(Promotion)) == 0
    assert seed_catalog(api_engine).products_inserted == 120


def test_seeded_catalog_supports_filters_promotions_cart_and_chat(api_engine):
    at = utc_now().replace(microsecond=0)
    seed_catalog(api_engine, at=at)
    with Session(api_engine) as session:
        products = {product.id: product for product in session.scalars(select(Product))}
        promotions = list(session.scalars(select(Promotion)))
    active = {p.product_id: p.discount_percent for p in promotions if p.starts_at <= at < p.ends_at}
    sold_out = next(product for product in products.values() if product.is_active and product.stock == 0)
    inactive = next(product for product in products.values() if not product.is_active)
    cola = next(product for product in products.values() if product.name == "Coca-Cola Original 1,5 L")
    promoted = next(product for product in products.values() if product.id in active and product.stock > 0)
    settings = Settings(_env_file=None, app_environment="development", jwt_secret_key=token_urlsafe(48))

    with TestClient(create_app(settings)) as client:
        items = []
        for offset in (0, 100):
            response = client.get("/api/v1/products", params={"limit": 100, "offset": offset, "sort": "price_asc"})
            assert response.status_code == 200
            assert response.json()["total"] == 115
            items.extend(response.json()["items"])
        assert len({item["id"] for item in items}) == 115
        assert sum(not item["available"] for item in items) == 10
        prices = [Decimal(item["final_price"]) for item in items]
        assert prices == sorted(prices)
        reverse_page = client.get("/api/v1/products", params={"sort": "price_desc"})
        assert reverse_page.status_code == 200
        reverse_prices = [Decimal(item["final_price"]) for item in reverse_page.json()["items"]]
        assert reverse_prices == sorted(prices, reverse=True)[:24]
        assert {item["id"]: item["discount_percent"] for item in items if item["discount_percent"]} == active
        assert inactive.id not in {item["id"] for item in items}

        options = client.get("/api/v1/products/filters").json()
        assert set(options["categories"]) == set(PRODUCTS_BY_CATEGORY)
        assert cola.brand in options["brands"]
        cola_price = discounted_price(cola.price, active.get(cola.id, 0))
        filtered = client.get("/api/v1/products", params={
            "q": cola.name.lower(), "category": cola.category, "brand": cola.brand,
            "min_price": str(cola_price), "max_price": str(cola_price),
        })
        assert filtered.status_code == 200
        assert [item["id"] for item in filtered.json()["items"]] == [cola.id]

        suggested = client.post("/api/v1/chat/messages", json={"message": f"precio de {cola.name}"})
        assert suggested.status_code == 200
        verified = next(item for item in suggested.json()["products"] if item["id"] == cola.id)
        assert Decimal(verified["price"]) == cola_price
        assert verified["is_alcoholic"] is False

        _, headers = register_account(client, "cliente-catalogo@example.com")
        for unavailable, status in ((sold_out, 409), (inactive, 404)):
            denied = client.post("/api/v1/cart/items", json={"product_id": unavailable.id, "quantity": 1}, headers=headers)
            assert denied.status_code == status
        sale_price = discounted_price(promoted.price, active[promoted.id])
        cart = client.post("/api/v1/cart/items", json={"product_id": promoted.id, "quantity": 1}, headers=headers)
        assert cart.status_code == 200, cart.text
        assert Decimal(cart.json()["total"]) == sale_price
        order = client.post("/api/v1/orders", headers=headers, json={
            "delivery_method": "pickup", "payment_method": "cash", "idempotency_key": str(uuid4()),
        })
        assert order.status_code == 201, order.text
        assert Decimal(order.json()["total"]) == sale_price

    assert seed_catalog(api_engine).products_inserted == 0
    with Session(api_engine) as session:
        assert session.get(Product, promoted.id).stock == promoted.stock - 1
