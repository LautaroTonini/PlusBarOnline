from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response, status
from sqlalchemy.orm import Session

from ..database import get_session
from ..models.user import User
from ..schemas.orders import (
    AdminOrderView,
    CartItemAdd,
    CartQuantity,
    CartView,
    CheckoutRequest,
    OrderStatusRequest,
    OrderView,
)
from ..services.age import InvalidBirthDate
from ..services.orders import (
    AdminPermissionRequired, CommerceConflict, CommerceNotFound, CommerceService, InactiveAccount, admin_view,
)
from .admin_dependencies import get_admin_user
from .dependencies import get_current_user, unauthorized


def get_commerce_service(session: Annotated[Session, Depends(get_session)], response: Response) -> CommerceService:
    response.headers["Cache-Control"] = "no-store"
    return CommerceService(session)


Customer = Annotated[User, Depends(get_current_user)]
Administrator = Annotated[User, Depends(get_admin_user)]
Service = Annotated[CommerceService, Depends(get_commerce_service)]
ItemId = Annotated[int, Path(gt=0, le=2_147_483_647)]
PageOffset = Annotated[int, Query(ge=0, le=2_147_483_647)]
PageLimit = Annotated[int, Query(ge=1, le=100)]
CONFLICT = {409: {"description": "La operación no puede completarse en el estado actual."}}
NOT_FOUND = {404: {"description": "El recurso no existe o no está disponible para la cuenta."}}

orders_router = APIRouter(tags=["Compras"], responses={401: {"description": "Autenticación requerida."}})
admin_orders_router = APIRouter(
    prefix="/admin/orders", tags=["Administración de pedidos"], dependencies=[Depends(get_admin_user)],
    responses={401: {"description": "Autenticación requerida."}, 403: {"description": "Permiso denegado."}},
)


def convert_error(error: ValueError) -> HTTPException:
    if isinstance(error, CommerceNotFound):
        return HTTPException(status.HTTP_404_NOT_FOUND, str(error))
    if isinstance(error, InvalidBirthDate):
        return HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error))
    if isinstance(error, InactiveAccount):
        return unauthorized(str(error))
    if isinstance(error, AdminPermissionRequired):
        return HTTPException(status.HTTP_403_FORBIDDEN, str(error))
    return HTTPException(status.HTTP_409_CONFLICT, str(error))


@orders_router.get("/cart", response_model=CartView, summary="Consultar el carrito propio")
def cart(user: Customer, service: Service) -> CartView:
    return service.cart(user.id)


@orders_router.post(
    "/cart/items", response_model=CartView, responses={**CONFLICT, **NOT_FOUND}, summary="Agregar unidades al carrito",
)
def add_cart_item(data: CartItemAdd, user: Customer, service: Service) -> CartView:
    try:
        return service.update_cart(user.id, data.product_id, data.quantity, add=True)
    except (CommerceConflict, CommerceNotFound, InactiveAccount) as error:
        raise convert_error(error) from None


@orders_router.put(
    "/cart/items/{product_id}", response_model=CartView, responses={**CONFLICT, **NOT_FOUND},
    summary="Fijar la cantidad de un producto",
)
def update_cart_item(product_id: ItemId, data: CartQuantity, user: Customer, service: Service) -> CartView:
    try:
        return service.update_cart(user.id, product_id, data.quantity)
    except (CommerceConflict, CommerceNotFound, InactiveAccount) as error:
        raise convert_error(error) from None


@orders_router.delete("/cart/items/{product_id}", response_model=CartView, summary="Quitar un producto del carrito")
def remove_cart_item(product_id: ItemId, user: Customer, service: Service) -> CartView:
    try:
        return service.update_cart(user.id, product_id, None)
    except InactiveAccount as error:
        raise convert_error(error) from None


@orders_router.post(
    "/orders", response_model=OrderView, status_code=status.HTTP_201_CREATED,
    responses={**CONFLICT, **NOT_FOUND}, summary="Confirmar un pedido",
)
def checkout(data: CheckoutRequest, user: Customer, service: Service) -> OrderView:
    try:
        return service.checkout(user.id, data)
    except (CommerceConflict, CommerceNotFound, InactiveAccount, InvalidBirthDate) as error:
        raise convert_error(error) from None


@orders_router.get("/orders", response_model=list[OrderView], summary="Listar mis pedidos")
def own_orders(user: Customer, service: Service, offset: PageOffset = 0, limit: PageLimit = 50):
    return service.orders(user.id, offset, limit)


@orders_router.get("/orders/{order_id}", response_model=OrderView, responses=NOT_FOUND, summary="Consultar un pedido propio")
def own_order(order_id: ItemId, user: Customer, service: Service):
    try:
        return service.order(order_id, user.id)
    except CommerceNotFound as error:
        raise convert_error(error) from None


@admin_orders_router.get("", response_model=list[AdminOrderView], summary="Listar los pedidos")
def admin_orders(service: Service, offset: PageOffset = 0, limit: PageLimit = 50) -> list[AdminOrderView]:
    return [admin_view(order) for order in service.orders(None, offset, limit)]


@admin_orders_router.get(
    "/{order_id}", response_model=AdminOrderView, responses=NOT_FOUND, summary="Consultar un pedido",
)
def admin_order(order_id: ItemId, service: Service) -> AdminOrderView:
    try:
        return admin_view(service.order(order_id))
    except CommerceNotFound as error:
        raise convert_error(error) from None


@admin_orders_router.patch(
    "/{order_id}/status", response_model=AdminOrderView, responses={**CONFLICT, **NOT_FOUND},
    summary="Cambiar el estado de un pedido",
)
def admin_update_status(
    order_id: ItemId, data: OrderStatusRequest, admin: Administrator, service: Service,
) -> AdminOrderView:
    try:
        return service.update_status(admin.id, order_id, data.status)
    except (CommerceConflict, CommerceNotFound, InactiveAccount, AdminPermissionRequired) as error:
        raise convert_error(error) from None
