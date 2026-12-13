from uuid import UUID

from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas.order import OrderCreate, OrderResponse
from app.services.order_service import create_order
from app.middleware.dependencies import get_current_user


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
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in {"client", "admin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "ACCESS_FORBIDDEN",
                "message": "Vous ne pouvez pas créer de commande.",
            },
        )
        
    # Le user_id envoyé dans le corps doit correspondre à l'identité authentifiée.
    if order_data.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "USER_ID_MISMATCH",
                "message": "Vous ne pouvez pas créer une commande pour cet utilisateur.",
            },
        )
    
    return create_order(
        db=db,
        restaurant_id=restaurant_id,
        user_id=order_data.user_id,
        items=order_data.items,
        promo_code=order_data.promo_code,
    )
