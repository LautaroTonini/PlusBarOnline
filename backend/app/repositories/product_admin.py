from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from ..models.catalog import Product, Promotion
from ..schemas.product_admin import MAX_STOCK, ProductCreate, ProductData, PromotionCreate


class ProductNotFound(Exception):
    pass


class StockOutOfRange(Exception):
    pass


class PromotionNotFound(Exception):
    pass


def _promotion_fields(data: PromotionCreate) -> dict:
    return {
        "discount_percent": data.discount_percent,
        "starts_at": data.starts_at.replace(tzinfo=None),
        "ends_at": data.ends_at.replace(tzinfo=None),
    }


class ProductAdminRepository:
    def __init__(self, session: Session):
        self.session = session

    def list_products(self, *, limit: int, offset: int) -> tuple[list[Product], int]:
        total = self.session.scalar(select(func.count()).select_from(Product)) or 0
        query = select(Product).order_by(Product.name, Product.id).offset(offset).limit(limit)
        return list(self.session.scalars(query)), total

    def get_product(self, product_id: int) -> Product:
        product = self.session.get(Product, product_id)
        if product is None:
            raise ProductNotFound
        return product

    def create_product(self, data: ProductCreate) -> Product:
        product = Product(**data.model_dump(mode="json", exclude={"price"}), price=data.price)
        self.session.add(product)
        self.session.commit()
        return product

    def save_product(self, product_id: int, data: ProductData) -> Product:
        product = self.get_product(product_id)
        for field, value in data.model_dump(mode="json", exclude={"price"}).items():
            setattr(product, field, value)
        product.price = data.price
        self.session.commit()
        self.session.refresh(product)
        return product

    def set_active(self, product_id: int, is_active: bool) -> Product:
        product = self.get_product(product_id)
        product.is_active = is_active
        self.session.commit()
        self.session.refresh(product)
        return product

    def adjust_stock(self, product_id: int, delta: int) -> Product:
        products = Product.__table__
        stock = products.c.stock
        valid = stock >= -delta if delta < 0 else stock <= MAX_STOCK - delta
        statement = (
            update(products)
            .where(products.c.id == product_id, valid)
            .values(stock=stock + delta)
        )
        result = self.session.execute(statement)
        product = self.get_product(product_id)
        if result.rowcount != 1:
            raise StockOutOfRange
        self.session.refresh(product)
        self.session.commit()
        return product

    def list_promotions(self, product_id: int, *, limit: int, offset: int) -> list[Promotion]:
        self.get_product(product_id)
        query = (
            select(Promotion)
            .where(Promotion.product_id == product_id)
            .order_by(Promotion.starts_at.desc(), Promotion.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(self.session.scalars(query))

    def create_promotion(self, product_id: int, data: PromotionCreate) -> Promotion:
        self.get_product(product_id)
        promotion = Promotion(product_id=product_id, **_promotion_fields(data))
        self.session.add(promotion)
        self.session.commit()
        return promotion

    def save_promotion(self, product_id: int, promotion_id: int, data: PromotionCreate) -> Promotion:
        promotion = self.session.scalar(
            select(Promotion).where(Promotion.id == promotion_id, Promotion.product_id == product_id)
        )
        if promotion is None:
            raise PromotionNotFound
        for field, value in _promotion_fields(data).items():
            setattr(promotion, field, value)
        self.session.commit()
        return promotion
