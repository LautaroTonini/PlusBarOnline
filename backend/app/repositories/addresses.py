from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Address
from ..schemas.addresses import AddressData


class AddressNotFound(Exception):
    pass


class AddressRepository:
    def __init__(self, session: Session, user_id: int):
        self.session = session
        self.user_id = user_id

    def _active_addresses(self):
        return select(Address).where(Address.user_id == self.user_id, Address.deleted_at.is_(None))

    def list(self) -> list[Address]:
        return list(self.session.scalars(self._active_addresses().order_by(Address.id)))

    def get(self, address_id: int, *, lock: bool = False) -> Address:
        query = self._active_addresses().where(Address.id == address_id)
        address = self.session.scalar(query.with_for_update() if lock else query)
        if address is None:
            raise AddressNotFound
        return address

    def create(self, data: AddressData) -> Address:
        address = Address(user_id=self.user_id, **data.model_dump())
        self.session.add(address)
        self.session.commit()
        return address

    def update(self, address_id: int, data: AddressData) -> Address:
        address = self.get(address_id, lock=True)
        for field, value in data.model_dump().items():
            setattr(address, field, value)
        self.session.commit()
        return address

    def remove(self, address_id: int) -> None:
        address = self.get(address_id, lock=True)
        address.deleted_at = datetime.now(timezone.utc).replace(tzinfo=None)
        self.session.commit()
