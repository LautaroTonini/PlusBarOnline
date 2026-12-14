"""Create shopping carts and orders."""

import sqlalchemy as sa
from alembic import op


revision = "e40400000004"
down_revision = "d30400000003"
branch_labels = None
depends_on = None

TABLE_OPTIONS = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}


def upgrade() -> None:
    op.create_table(
        "cart_items",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("user_id", "product_id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_cart_item_user"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], name="fk_cart_item_product"),
        sa.CheckConstraint("quantity BETWEEN 1 AND 999", name="ck_cart_item_quantity"),
        **TABLE_OPTIONS,
    )
    op.create_table(
        "orders",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("idempotency_key", sa.String(36), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("delivery_method", sa.String(10), nullable=False),
        sa.Column("address_id", sa.Integer()),
        sa.Column("delivery_address", sa.JSON(none_as_null=True)),
        sa.Column("payment_method", sa.String(16), nullable=False),
        sa.Column("payment_status", sa.String(10), nullable=False),
        sa.Column("subtotal", sa.Numeric(18, 2), nullable=False),
        sa.Column("discount", sa.Numeric(18, 2), nullable=False),
        sa.Column("total", sa.Numeric(18, 2), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_order_user"),
        sa.ForeignKeyConstraint(["address_id"], ["addresses.id"], name="fk_order_address"),
        sa.UniqueConstraint("user_id", "idempotency_key", name="uq_orders_user_idempotency"),
        sa.CheckConstraint(
            "status IN ('pending','preparing','ready_for_pickup','shipped','completed','cancelled')",
            name="ck_orders_status",
        ),
        sa.CheckConstraint(
            "(delivery_method = 'shipping' AND address_id IS NOT NULL) OR "
            "(delivery_method = 'pickup' AND address_id IS NULL)",
            name="ck_orders_delivery",
        ),
        sa.CheckConstraint("payment_method IN ('cash','bank_transfer','card')", name="ck_orders_payment_method"),
        sa.CheckConstraint("payment_status = 'pending'", name="ck_orders_payment_status"),
        sa.CheckConstraint("subtotal >= 0 AND discount >= 0 AND total = subtotal - discount AND total >= 0",
                           name="ck_orders_totals"),
        **TABLE_OPTIONS,
    )
    op.create_index("ix_orders_user_id_id", "orders", ["user_id", "id"])
    op.create_table(
        "order_items",
        sa.Column("order_id", sa.Integer(), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("product_name", sa.String(255), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("discount_percent", sa.Integer(), nullable=False),
        sa.Column("final_unit_price", sa.Numeric(12, 2), nullable=False),
        sa.PrimaryKeyConstraint("order_id", "product_id"),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"], name="fk_order_item_order"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], name="fk_order_item_product"),
        sa.CheckConstraint("quantity BETWEEN 1 AND 999", name="ck_order_item_quantity"),
        sa.CheckConstraint("discount_percent BETWEEN 0 AND 100", name="ck_order_item_discount"),
        sa.CheckConstraint("unit_price >= 0 AND final_unit_price >= 0 AND final_unit_price <= unit_price",
                           name="ck_order_item_prices"),
        **TABLE_OPTIONS,
    )


def downgrade() -> None:
    op.drop_table("order_items")
    op.drop_index("ix_orders_user_id_id", table_name="orders")
    op.drop_table("orders")
    op.drop_table("cart_items")
