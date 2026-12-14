from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_session
from ..repositories.catalog import list_filters, list_products
from ..schemas.catalog import CatalogFilters, CatalogPage, CatalogQuery


catalog_router = APIRouter(prefix="/products", tags=["Catálogo"])


@catalog_router.get("", summary="Consultar el catálogo público")
def get_products(
    query: Annotated[CatalogQuery, Query()],
    session: Annotated[Session, Depends(get_session)],
) -> CatalogPage:
    """Filtra productos activos por nombre, categoría, marca y precio final."""
    return list_products(session, query)


@catalog_router.get("/filters", summary="Consultar categorías y marcas del catálogo")
def get_filters(session: Annotated[Session, Depends(get_session)]) -> CatalogFilters:
    return list_filters(session)
