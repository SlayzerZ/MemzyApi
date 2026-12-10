from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query, Header
from fastapi.responses import JSONResponse
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import Order
from app.schemas.order import OrderListResponse, OrderResponse
from app.schemas.payment import PaymentCreate, PaymentResponse
from app.services.payment_service import create_payment

router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)

# GET /api/v1/orders
@router.get("", response_model=OrderListResponse)
def list_orders(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    total = db.scalar(
        select(func.count()).select_from(Order)
    ) or 0

    statement = (
        select(Order)
        .options(selectinload(Order.items))
        .order_by(Order.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    orders = db.scalars(statement).all()

    return OrderListResponse(
        items=orders,
        total=total,
        limit=limit,
        offset=offset,
    )


# GET /api/v1/orders/{order_id}
@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    responses={
        404: {"description": "Commande introuvable"}
    },
)
def get_order(
    order_id: UUID,
    db: Session = Depends(get_db),
):
    statement = (
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.id == order_id)
    )

    order = db.scalar(statement)

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "ORDER_NOT_FOUND",
                "message": "La commande demandée est introuvable.",
            },
        )

    return order



@router.post(
    "/{order_id}/payments",
    response_model=PaymentResponse,
    status_code=201,
)
def pay_order(
    order_id: UUID,
    payment_data: PaymentCreate,
    idempotency_key: str | None = Header(
        default=None,
        alias="Idempotency-Key",
    ),
    db: Session = Depends(get_db),
):
    if not idempotency_key or not idempotency_key.strip():
        raise HTTPException(
            status_code=400,
            detail={
                "code": "IDEMPOTENCY_KEY_REQUIRED",
                "message": (
                    "L'en-tête Idempotency-Key est obligatoire."
                ),
            },
        )

    if len(idempotency_key) > 255:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "IDEMPOTENCY_KEY_TOO_LONG",
                "message": "La clé ne doit pas dépasser 255 caractères.",
            },
        )

    status_code, response_body = create_payment(
        db=db,
        order_id=order_id,
        payment_method=payment_data.payment_method,
        idempotency_key=idempotency_key.strip(),
    )

    return JSONResponse(
        status_code=status_code,
        content=response_body,
    )
