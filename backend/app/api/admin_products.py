from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from ..database import get_session
from ..repositories.product_admin import ProductAdminRepository, ProductNotFound, PromotionNotFound, StockOutOfRange
from ..schemas.product_admin import (
    ProductAdminList,
    ProductAdminResponse,
    ProductCreate,
    ProductData,
    ProductStatusUpdate,
    PromotionAdminResponse,
    PromotionCreate,
    StockAdjustment,
)
from .admin_dependencies import get_admin_user
from .auth import AuthRoute


router = APIRouter(
    prefix="/admin/products",
    tags=["Administración de productos"],
    route_class=AuthRoute,
    dependencies=[Depends(get_admin_user)],
    responses={
        401: {"description": "Sesión no válida"},
        403: {"description": "Cuenta sin permisos administrativos"},
    },
)
ProductId = Annotated[int, Path(ge=1, le=2_147_483_647)]
PromotionId = Annotated[int, Path(ge=1, le=2_147_483_647)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=2_147_483_647)]
not_found = {404: {"description": "Producto no encontrado"}}


def get_repository(session: Annotated[Session, Depends(get_session)]):
    try:
        yield ProductAdminRepository(session)
    except ProductNotFound:
        raise HTTPException(status_code=404, detail="Producto no encontrado.") from None


Repository = Annotated[ProductAdminRepository, Depends(get_repository)]


@router.get("", summary="Listar productos para administración", response_model=ProductAdminList)
def list_products(repository: Repository, limit: Limit = 30, offset: Offset = 0):
    items, total = repository.list_products(limit=limit, offset=offset)
    return {"items": items, "total": total}


@router.post(
    "", summary="Registrar un producto",
    response_model=ProductAdminResponse, status_code=status.HTTP_201_CREATED,
)
def create_product(data: ProductCreate, repository: Repository):
    return repository.create_product(data)


@router.put(
    "/{product_id}", summary="Modificar los datos y el precio de un producto",
    response_model=ProductAdminResponse, responses=not_found,
)
def save_product(product_id: ProductId, data: ProductData, repository: Repository):
    return repository.save_product(product_id, data)


@router.put(
    "/{product_id}/status", summary="Activar o desactivar un producto",
    response_model=ProductAdminResponse, responses=not_found,
)
def update_status(product_id: ProductId, data: ProductStatusUpdate, repository: Repository):
    return repository.set_active(product_id, data.is_active)


@router.post(
    "/{product_id}/stock-adjustments", summary="Registrar un ajuste de stock",
    response_model=ProductAdminResponse,
    responses={**not_found, 409: {"description": "El ajuste excede el rango admitido de stock"}},
)
def adjust_stock(product_id: ProductId, data: StockAdjustment, repository: Repository):
    try:
        return repository.adjust_stock(product_id, data.delta)
    except StockOutOfRange:
        raise HTTPException(
            status_code=409, detail="El ajuste dejaría el stock fuera del rango permitido."
        ) from None


@router.get(
    "/{product_id}/promotions", summary="Consultar promociones de un producto",
    response_model=list[PromotionAdminResponse], responses=not_found,
)
def list_promotions(product_id: ProductId, repository: Repository, limit: Limit = 30, offset: Offset = 0):
    return repository.list_promotions(product_id, limit=limit, offset=offset)


@router.post(
    "/{product_id}/promotions", summary="Crear una promoción de producto",
    response_model=PromotionAdminResponse,
    status_code=status.HTTP_201_CREATED, responses=not_found,
)
def create_promotion(product_id: ProductId, data: PromotionCreate, repository: Repository):
    return repository.create_promotion(product_id, data)


@router.put(
    "/{product_id}/promotions/{promotion_id}", summary="Modificar una promoción de producto",
    response_model=PromotionAdminResponse, responses={404: {"description": "Promoción no encontrada"}},
)
def save_promotion(product_id: ProductId, promotion_id: PromotionId, data: PromotionCreate, repository: Repository):
    try:
        return repository.save_promotion(product_id, promotion_id, data)
    except PromotionNotFound:
        raise HTTPException(status_code=404, detail="Promoción no encontrada para este producto.") from None
