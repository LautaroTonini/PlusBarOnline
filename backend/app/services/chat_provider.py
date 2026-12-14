from collections.abc import Awaitable, Callable
from typing import TYPE_CHECKING, Annotated, Protocol

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from ..schemas.chat import ChatProduct

if TYPE_CHECKING:
    from .chat import ChatContext


CatalogLookup = Callable[[list[int]], Awaitable[list[ChatProduct]]]
ProductId = Annotated[int, Field(strict=True, gt=0, le=2_147_483_647)]


class ProviderUnavailable(Exception):
    pass


class ProviderSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_ids: list[ProductId] = Field(max_length=3)
    recipe_ids: list[Annotated[str, StringConstraints(min_length=1, max_length=40)]] = Field(max_length=2)


class ChatProvider(Protocol):
    async def select(self, context: "ChatContext", lookup: CatalogLookup) -> ProviderSelection: ...
