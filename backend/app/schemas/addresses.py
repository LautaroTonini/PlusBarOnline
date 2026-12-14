from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints


class AddressData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
    street: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    number: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]
    unit: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)] | None = None
    city: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    province: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    postal_code: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]
    country: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class AddressResponse(AddressData):
    model_config = ConfigDict(from_attributes=True)

    id: int
