from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response, status
from sqlalchemy.orm import Session

from ..database import get_session
from ..models import Address, User
from ..repositories.addresses import AddressNotFound, AddressRepository
from ..schemas.addresses import AddressData, AddressResponse
from .auth import AuthRoute
from .dependencies import get_current_user


def get_address_repository(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
    response: Response,
) -> AddressRepository:
    response.headers["Cache-Control"] = "no-store"
    return AddressRepository(session, user.id)


Repository = Annotated[AddressRepository, Depends(get_address_repository)]
AddressId = Annotated[int, Path(ge=1, le=2_147_483_647)]
not_found = {404: {"description": "Dirección no encontrada"}}
address_router = APIRouter(
    prefix="/users/me/addresses",
    tags=["Direcciones"],
    route_class=AuthRoute,
    responses={401: {"description": "Sesión inválida"}},
)


def missing_address() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dirección no encontrada")


@address_router.get("", summary="Listar mis direcciones", response_model=list[AddressResponse])
def list_addresses(repository: Repository) -> list[Address]:
    return repository.list()


@address_router.post("", summary="Agregar una dirección", response_model=AddressResponse, status_code=201)
def create_address(data: AddressData, repository: Repository) -> Address:
    return repository.create(data)


@address_router.get("/{address_id}", summary="Consultar una dirección", response_model=AddressResponse, responses=not_found)
def read_address(address_id: AddressId, repository: Repository) -> Address:
    try:
        return repository.get(address_id)
    except AddressNotFound:
        raise missing_address() from None


@address_router.put("/{address_id}", summary="Modificar una dirección", response_model=AddressResponse, responses=not_found)
def update_address(address_id: AddressId, data: AddressData, repository: Repository) -> Address:
    try:
        return repository.update(address_id, data)
    except AddressNotFound:
        raise missing_address() from None


@address_router.delete("/{address_id}", summary="Eliminar una dirección", status_code=204, responses=not_found)
def remove_address(address_id: AddressId, repository: Repository) -> None:
    try:
        repository.remove(address_id)
    except AddressNotFound:
        raise missing_address() from None
