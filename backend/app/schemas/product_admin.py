from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated, Self

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    StrictBool,
    StringConstraints,
    field_serializer,
    model_validator,
)


MAX_STOCK = 2_147_483_647
ProductName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]
ProductLabel = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Description = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
Price = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=2)]
ProductImageUrl = HttpUrl | Annotated[
    str, StringConstraints(pattern=r"^/catalog-placeholders/[a-z0-9-]+\.png$", max_length=2048)
]


class ProductData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: ProductName
    description: Description | None = None
    image_url: ProductImageUrl | None = None
    category: ProductLabel
    brand: ProductLabel
    price: Price
    is_alcoholic: StrictBool

    @model_validator(mode="after")
    def validate_image_url(self) -> Self:
        if isinstance(self.image_url, HttpUrl) and (
            self.image_url.username is not None
            or self.image_url.password is not None
            or len(str(self.image_url)) > 2048
        ):
            raise ValueError("Ingresá una URL pública de imagen sin credenciales y de hasta 2048 caracteres.")
        return self


class ProductCreate(ProductData):
    stock: Annotated[int, Field(ge=0, le=MAX_STOCK, strict=True)] = 0
    is_active: StrictBool = True


class ProductStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_active: StrictBool


class StockAdjustment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    delta: Annotated[int, Field(ge=-MAX_STOCK, le=MAX_STOCK, strict=True)]

    @model_validator(mode="after")
    def reject_no_change(self) -> Self:
        if self.delta == 0:
            raise ValueError("El ajuste de stock debe ser distinto de cero.")
        return self


class ProductAdminResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    image_url: str | None
    category: str
    brand: str
    price: Decimal
    stock: int
    is_active: bool
    is_alcoholic: bool


class ProductAdminList(BaseModel):
    items: list[ProductAdminResponse]
    total: int


class PromotionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    discount_percent: Annotated[int, Field(ge=1, le=100, strict=True)]
    starts_at: AwareDatetime
    ends_at: AwareDatetime

    @model_validator(mode="after")
    def validate_period(self) -> Self:
        try:
            self.starts_at = self.starts_at.astimezone(timezone.utc).replace(microsecond=0)
            self.ends_at = self.ends_at.astimezone(timezone.utc).replace(microsecond=0)
        except OverflowError:
            raise ValueError("Ingresá fechas válidas para la promoción.") from None
        if self.ends_at <= self.starts_at:
            raise ValueError("El fin de la promoción debe ser posterior al inicio.")
        if min(self.starts_at.year, self.ends_at.year) < 1000:
            raise ValueError("Ingresá fechas válidas para la promoción.")
        return self


class PromotionAdminResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    discount_percent: int
    starts_at: datetime
    ends_at: datetime

    @field_serializer("starts_at", "ends_at")
    def serialize_utc(self, value: datetime) -> str:
        return value.replace(tzinfo=timezone.utc).isoformat()
