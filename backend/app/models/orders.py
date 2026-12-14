from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, JSON, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class CartItem(Base):
    __tablename__ = "cart_items"
    __table_args__ = (
        CheckConstraint("quantity BETWEEN 1 AND 999", name="ck_cart_item_quantity"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", name="fk_cart_item_user"), primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", name="fk_cart_item_product"), primary_key=True)
    quantity: Mapped[int]


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        UniqueConstraint("user_id", "idempotency_key", name="uq_orders_user_idempotency"),
        Index("ix_orders_user_id_id", "user_id", "id"),
        CheckConstraint(
            "status IN ('pending','preparing','ready_for_pickup','shipped','completed','cancelled')",
            name="ck_orders_status",
        ),
        CheckConstraint(
            "(delivery_method = 'shipping' AND address_id IS NOT NULL) OR "
            "(delivery_method = 'pickup' AND address_id IS NULL)",
            name="ck_orders_delivery",
        ),
        CheckConstraint("payment_method IN ('cash','bank_transfer','card')", name="ck_orders_payment_method"),
        CheckConstraint("payment_status = 'pending'", name="ck_orders_payment_status"),
        CheckConstraint("subtotal >= 0 AND discount >= 0 AND total = subtotal - discount AND total >= 0",
                        name="ck_orders_totals"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", name="fk_order_user"))
    idempotency_key: Mapped[str] = mapped_column(String(36))
    status: Mapped[str] = mapped_column(String(20), default="pending")
    delivery_method: Mapped[str] = mapped_column(String(10))
    address_id: Mapped[int | None] = mapped_column(ForeignKey("addresses.id", name="fk_order_address"))
    delivery_address: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    payment_method: Mapped[str] = mapped_column(String(16))
    payment_status: Mapped[str] = mapped_column(String(10), default="pending")
    subtotal: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    discount: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    total: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None)
    )

    items: Mapped[list["OrderItem"]] = relationship(lazy="selectin", order_by="OrderItem.product_id")


class OrderItem(Base):
    __tablename__ = "order_items"
    __table_args__ = (
        CheckConstraint("quantity BETWEEN 1 AND 999", name="ck_order_item_quantity"),
        CheckConstraint("discount_percent BETWEEN 0 AND 100", name="ck_order_item_discount"),
        CheckConstraint("unit_price >= 0 AND final_unit_price >= 0 AND final_unit_price <= unit_price",
                        name="ck_order_item_prices"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", name="fk_order_item_order"), primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", name="fk_order_item_product"), primary_key=True)
    product_name: Mapped[str] = mapped_column(String(255))
    quantity: Mapped[int]
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    discount_percent: Mapped[int]
    final_unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
