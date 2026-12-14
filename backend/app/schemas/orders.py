from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


MAX_QUANTITY = 999
PositiveId = Annotated[int, Field(gt=0, le=2_147_483_647)]
Quantity = Annotated[int, Field(strict=True, ge=1, le=MAX_QUANTITY)]
DeliveryMethod = Literal["shipping", "pickup"]
PaymentMethod = Literal["cash", "bank_transfer", "card"]
OrderStatus = Literal["pending", "preparing", "ready_for_pickup", "shipped", "completed", "cancelled"]


class CartQuantity(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quantity: Quantity


class CartItemAdd(CartQuantity):
    product_id: PositiveId


class PriceSummary(BaseModel):
    subtotal: Decimal
    discount: Decimal
    total: Decimal


class PricedItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    product_name: str
    quantity: int
    unit_price: Decimal
    discount_percent: int
    final_unit_price: Decimal


class CartItemView(PricedItem):
    available: bool
    stock: int


class CartView(PriceSummary):
    items: list[CartItemView]
    can_checkout: bool


class CheckoutRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    delivery_method: DeliveryMethod
    address_id: PositiveId | None = None
    payment_method: PaymentMethod
    idempotency_key: UUID

    @model_validator(mode="after")
    def validate_delivery_address(self) -> "CheckoutRequest":
        if self.delivery_method == "shipping" and self.address_id is None:
            raise ValueError("Seleccioná una dirección de envío.")
        if self.delivery_method == "pickup" and self.address_id is not None:
            raise ValueError("El retiro en el local no requiere dirección.")
        return self


class OrderAddress(BaseModel):
    label: str
    street: str
    number: str
    unit: str | None
    city: str
    province: str
    postal_code: str
    country: str


class OrderView(PriceSummary):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: OrderStatus
    delivery_method: DeliveryMethod
    delivery_address: OrderAddress | None
    payment_method: PaymentMethod
    payment_status: Literal["pending"]
    created_at: datetime
    items: list[PricedItem]


class AdminOrderView(OrderView):
    user_id: int
    allowed_statuses: list[OrderStatus]


class OrderStatusRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: OrderStatus
