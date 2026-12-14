from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, model_validator


class CatalogQuery(BaseModel):
    q: Annotated[str, StringConstraints(strip_whitespace=True, max_length=150)] = ""
    category: Annotated[str, StringConstraints(strip_whitespace=True, max_length=100)] = ""
    brand: Annotated[str, StringConstraints(strip_whitespace=True, max_length=100)] = ""
    min_price: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    max_price: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    sort: Literal["price_asc", "price_desc"] | None = None
    limit: int = Field(default=24, ge=1, le=100)
    offset: int = Field(default=0, ge=0, le=2_147_483_647)

    @model_validator(mode="after")
    def validate_price_range(self):
        if self.min_price is not None and self.max_price is not None and self.min_price > self.max_price:
            raise ValueError("El precio mínimo debe ser menor o igual al precio máximo.")
        return self


class CatalogProduct(BaseModel):
    id: int
    name: str
    description: str | None
    image_url: str | None
    category: str
    brand: str
    price: Decimal
    final_price: Decimal
    discount_percent: int
    available: bool
    is_alcoholic: bool


class CatalogPage(BaseModel):
    items: list[CatalogProduct]
    total: int
    limit: int
    offset: int


class CatalogFilters(BaseModel):
    categories: list[str]
    brands: list[str]
