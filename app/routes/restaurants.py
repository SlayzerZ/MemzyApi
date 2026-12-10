from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.order import OrderCreate, OrderResponse
from app.services.order_service import create_order


router = APIRouter(
    prefix="/restaurants",
    tags=["Restaurants"],
)


@router.post(
    "/{restaurant_id}/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_restaurant_order(
    restaurant_id: UUID,
    order_data: OrderCreate,
    db: Session = Depends(get_db),
):
    return create_order(
        db=db,
        restaurant_id=restaurant_id,
        user_id=order_data.user_id,
        items=order_data.items,
        promo_code=order_data.promo_code,
    )
