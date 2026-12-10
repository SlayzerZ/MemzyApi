from uuid import UUID
from decimal import Decimal
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PromoCodeCreate(BaseModel):
    code: str = Field(min_length=3, max_length=50)
    discount_percent: Decimal = Field(gt=0, le=100, decimal_places=2)
    max_uses: int | None = Field(default=None, gt=0)
    starts_at: datetime
    expires_at: datetime | None = None


class PromoCodeResponse(BaseModel):
    id: UUID
    code: str
    discount_percent: Decimal
    max_uses: int | None
    uses_count: int
    is_active: bool
    starts_at: datetime
    expires_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)