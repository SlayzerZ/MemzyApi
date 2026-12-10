from uuid import UUID
from decimal import Decimal
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


# Données envoyées par le client
class PaymentCreate(BaseModel):
    payment_method: Literal["card", "cash"]


# Réponse de l'API
class PaymentResponse(BaseModel):
    id: UUID
    order_id: UUID
    amount: Decimal
    payment_method: Literal["card", "cash"]
    status: Literal["paid", "failed"]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
