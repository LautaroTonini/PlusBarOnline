from sqlalchemy import BigInteger, cast, func, select
from sqlalchemy.orm import Session

from ..models.catalog import Product
from ..schemas.catalog import CatalogFilters, CatalogPage, CatalogProduct, CatalogQuery
from ..services.pricing import active_discount_query, discounted_price


def list_products(session: Session, query: CatalogQuery) -> CatalogPage:
    promotions = active_discount_query().subquery()
    discount = func.coalesce(promotions.c.discount_percent, 0)
    # Round positive prices exactly in integer cents for filtering and sorting.
    base_cents = cast(func.round(Product.price * 100, 0), BigInteger)
    final_cents = func.floor((base_cents * (100 - discount) + 50) / 100)
    products = (
        select(Product, discount)
        .outerjoin(promotions, promotions.c.product_id == Product.id)
        .where(Product.is_active.is_(True))
    )
    if query.q:
        products = products.where(Product.name.icontains(query.q, autoescape=True))
    if query.category:
        products = products.where(Product.category == query.category)
    if query.brand:
        products = products.where(Product.brand == query.brand)
    if query.min_price is not None:
        products = products.where(final_cents >= int(query.min_price * 100))
    if query.max_price is not None:
        products = products.where(final_cents <= int(query.max_price * 100))

    total = session.scalar(select(func.count()).select_from(products.subquery())) or 0
    if query.sort == "price_asc":
        products = products.order_by(final_cents.asc())
    elif query.sort == "price_desc":
        products = products.order_by(final_cents.desc())
    page = products.order_by(Product.name, Product.id).limit(query.limit).offset(query.offset)
    items = [
        CatalogProduct(
            id=product.id,
            name=product.name,
            description=product.description,
            image_url=product.image_url,
            category=product.category,
            brand=product.brand,
            price=product.price,
            final_price=discounted_price(product.price, percentage),
            discount_percent=percentage,
            available=product.stock > 0,
            is_alcoholic=product.is_alcoholic,
        )
        for product, percentage in session.execute(page)
    ]
    return CatalogPage(items=items, total=total, limit=query.limit, offset=query.offset)


def list_filters(session: Session) -> CatalogFilters:
    categories = select(Product.category).where(Product.is_active.is_(True)).distinct().order_by(Product.category)
    brands = select(Product.brand).where(Product.is_active.is_(True)).distinct().order_by(Product.brand)
    return CatalogFilters(categories=list(session.scalars(categories)), brands=list(session.scalars(brands)))
