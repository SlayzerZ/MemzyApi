from uuid import UUID
from decimal import Decimal
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# Données envoyées par le client pour chaque plat commandé
class OrderItemCreate(BaseModel):
    menu_item_id: UUID
    quantity: int = Field(gt=0)


# Données envoyées pour créer une commande
class OrderCreate(BaseModel):
    user_id: UUID
    items: list[OrderItemCreate] = Field(min_length=1)
    promo_code: str | None = Field(default=None, min_length=3, max_length=50)


# Représentation d'une ligne de commande
class OrderItemResponse(BaseModel):
    id: UUID
    menu_item_id: UUID
    name: str
    quantity: int
    unit_price: Decimal

    model_config = ConfigDict(from_attributes=True)


# Représentation complète d'une commande
class OrderResponse(BaseModel):
    id: UUID
    user_id: UUID
    restaurant_id: UUID
    items: list[OrderItemResponse]
    total: Decimal
    status: Literal[
        "pending",
        "confirmed",
        "preparing",
        "delivered",
        "cancelled",
    ]
    payment_status: Literal["unpaid", "paid", "failed"]
    created_at: datetime
    subtotal: Decimal
    discount_amount: Decimal
    promo_code: str | None

    model_config = ConfigDict(from_attributes=True)


# Réponse pour la liste paginée des commandes
class OrderListResponse(BaseModel):
    items: list[OrderResponse]
    total: int
    limit: int
    offset: int
