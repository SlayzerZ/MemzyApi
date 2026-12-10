from uuid import UUID
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class RestaurantResponse(BaseModel):
    id: UUID
    name: str
    address: str
    is_open: bool

    model_config = ConfigDict(from_attributes=True)


class MenuItemResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    price: Decimal
    is_available: bool

    model_config = ConfigDict(from_attributes=True)
