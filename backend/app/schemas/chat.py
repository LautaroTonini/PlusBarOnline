from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


ChatText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=400)]


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: ChatText
    recent_questions: list[ChatText] = Field(default_factory=list, max_length=4)


class ChatProduct(BaseModel):
    id: int
    name: str
    brand: str
    category: str
    description: str | None
    image_url: str | None = None
    price: Decimal
    discount_percent: int
    is_alcoholic: bool


class ChatRecipe(BaseModel):
    id: str
    name: str
    ingredients: tuple[str, ...]
    instructions: str
    is_alcoholic: bool


class ChatResponse(BaseModel):
    answer: str
    recipes: list[ChatRecipe]
    products: list[ChatProduct]
    provider_unavailable: bool = False
