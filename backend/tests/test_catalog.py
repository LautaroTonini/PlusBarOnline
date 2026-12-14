from datetime import datetime, timedelta
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.main import create_app
from app.models.catalog import Product, Promotion
from app.services.pricing import active_discounts, discounted_price, utc_now


@pytest.fixture
def catalog(api_engine):
    now = utc_now()
    with Session(api_engine) as session:
        product = Product(
            name="Jugo 100% naranja", category="Sin alcohol", brand="Fruta",
            stock=7, price=Decimal("10.05"), is_alcoholic=False,
        )
        session.add_all([
            product,
            Product(name="Soda", category="Sin alcohol", brand="Agua", stock=0, price=Decimal("5.00")),
            Product(name="Vino", category="Vinos", brand="Cepa", stock=2, price=Decimal("12.00"), is_alcoholic=True),
            Product(name="Descontinuado", category="Oculta", brand="Inactiva", stock=5, price=Decimal("1"), is_active=False),
        ])
        session.flush()
        session.add_all([
            Promotion(product_id=product.id, discount_percent=50, starts_at=now - timedelta(days=1), ends_at=now + timedelta(days=1)),
            Promotion(product_id=product.id, discount_percent=10, starts_at=now - timedelta(days=1), ends_at=now + timedelta(days=1)),
            Promotion(product_id=product.id, discount_percent=95, starts_at=now - timedelta(days=2), ends_at=now - timedelta(days=1)),
            Promotion(product_id=product.id, discount_percent=90, starts_at=now + timedelta(days=1), ends_at=now + timedelta(days=2)),
        ])
        session.commit()
    with TestClient(create_app()) as client:
        yield client


def test_public_catalog_hides_inactive_and_shows_effective_availability_and_discount(catalog):
    response = catalog.get("/api/v1/products")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    products = {item["name"]: item for item in body["items"]}
    assert products["Jugo 100% naranja"]["discount_percent"] == 50
    assert products["Jugo 100% naranja"]["final_price"] == "5.03"
    assert products["Jugo 100% naranja"]["available"] is True
    assert products["Soda"]["available"] is False
    assert products["Vino"]["is_alcoholic"] is True
    assert products["Vino"]["discount_percent"] == 0
    assert "stock" not in products["Vino"]
    assert "Descontinuado" not in products


def test_catalog_combines_search_fields_and_final_price_ranges(catalog):
    response = catalog.get("/api/v1/products", params={
        "q": "100%", "brand": "Fruta", "category": "Sin alcohol", "min_price": "5.03", "max_price": "5.03",
    })
    assert response.status_code == 200
    assert [item["name"] for item in response.json()["items"]] == ["Jugo 100% naranja"]
    assert catalog.get("/api/v1/products", params={"q": "%"}).json()["total"] == 1
    assert catalog.get("/api/v1/products", params={"q": "NARANJA"}).json()["total"] == 1
    assert catalog.get("/api/v1/products", params={"max_price": "5.02"}).json()["total"] == 1
    assert catalog.get("/api/v1/products", params={"min_price": "9", "max_price": "2"}).status_code == 422


@pytest.mark.parametrize(("sort", "names"), [
    ("price_asc", ["Soda", "Jugo 100% naranja", "Vino"]),
    ("price_desc", ["Vino", "Jugo 100% naranja", "Soda"]),
])
def test_catalog_orders_by_discounted_price(catalog, sort, names):
    body = catalog.get("/api/v1/products", params={"sort": sort}).json()
    assert [item["name"] for item in body["items"]] == names
    middle = catalog.get("/api/v1/products", params={"sort": sort, "limit": 1, "offset": 1}).json()
    assert middle["total"] == 3
    assert [item["name"] for item in middle["items"]] == names[1:2]


def test_catalog_filters_list_only_active_products(catalog):
    response = catalog.get("/api/v1/products/filters")
    assert response.status_code == 200
    assert response.json() == {"categories": ["Sin alcohol", "Vinos"], "brands": ["Agua", "Cepa", "Fruta"]}


def test_catalog_swagger_lists_public_paths(catalog):
    paths = catalog.get("/openapi.json").json()["paths"]
    for path in ("/api/v1/products", "/api/v1/products/filters"):
        assert not paths[path]["get"].get("security")


def test_promotion_window_is_start_inclusive_and_end_exclusive(api_engine):
    start = datetime(2026, 12, 14, 12, 0)
    end = start + timedelta(hours=1)
    with Session(api_engine) as session:
        product = Product(name="Soda", category="Sin alcohol", brand="Agua", price=Decimal("5"))
        session.add(product)
        session.flush()
        session.add(Promotion(product_id=product.id, discount_percent=25, starts_at=start, ends_at=end))
        session.flush()
        assert active_discounts(session, [product.id], start) == {product.id: 25}
        assert active_discounts(session, [product.id], end) == {}
        assert active_discounts(session, []) == {}
        assert discounted_price(Decimal("10.05"), 50) == Decimal("5.03")


def test_database_rejects_negative_inventory(api_engine):
    with Session(api_engine) as session:
        session.add(Product(name="Soda", category="Sin alcohol", brand="Agua", stock=-1, price=Decimal("5")))
        with pytest.raises(IntegrityError):
            session.flush()
