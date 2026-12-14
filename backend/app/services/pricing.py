from collections.abc import Iterable
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import BigInteger, cast, func, select
from sqlalchemy.orm import Session

from ..models.catalog import Product, Promotion


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def active_discount_query(at: datetime | None = None):
    moment = at if at is not None else utc_now()
    return (
        select(Promotion.product_id, func.max(Promotion.discount_percent).label("discount_percent"))
        .where(Promotion.starts_at <= moment, Promotion.ends_at > moment)
        .group_by(Promotion.product_id)
    )


def active_discounts(
    session: Session, product_ids: Iterable[int], at: datetime | None = None,
) -> dict[int, int]:
    ids = tuple(product_ids)
    if not ids:
        return {}
    query = active_discount_query(at).where(Promotion.product_id.in_(ids))
    return {product_id: percentage for product_id, percentage in session.execute(query)}


def discounted_price_cents(discount):
    base_cents = cast(func.round(Product.price * 100, 0), BigInteger)
    return func.floor((base_cents * (100 - discount) + 50) / 100)


def discounted_price(price: Decimal, discount_percent: int) -> Decimal:
    return (price * (100 - discount_percent) / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
