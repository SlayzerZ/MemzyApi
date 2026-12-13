from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query, Header
from fastapi.responses import JSONResponse
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import Order, User
from app.schemas.order import OrderListResponse, OrderResponse
from app.schemas.payment import PaymentCreate, PaymentResponse
from app.services.payment_service import create_payment
from app.middleware.dependencies import get_current_user

router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)

def check_order_access(order: Order, current_user: User):
    """
    Vérifie si l'utilisateur peut accéder à cette commande.
    """

    if current_user.role == "admin":
        return

    if current_user.role == "client" and order.user_id == current_user.id:
        return

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={
            "code": "ORDER_NOT_FOUND",
            "message": "La commande demandée est introuvable.",
        },
    )

# GET /api/v1/orders
@router.get("", response_model=OrderListResponse)
def list_orders(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Les livreurs n'ont pas encore de système d'affectation.
    if current_user.role == "delivery":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "ACCESS_FORBIDDEN",
                "message": "Accès réservé aux clients et administrateurs.",
            },
        )
    
    statement = select(Order)
    
    # Un client ne voit que ses commandes.
    if current_user.role == "client":
        statement = statement.where(Order.user_id == current_user.id)

    total_statement = (
        select(func.count()).select_from(statement.subquery())
    )
    
    total = db.scalar(total_statement) or 0

    orders_statement = (
        statement
        .options(selectinload(Order.items))
        .order_by(Order.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    orders = db.scalars(orders_statement).all()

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
    current_user: User = Depends(get_current_user),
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
        
    check_order_access(order, current_user)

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
    current_user: User = Depends(get_current_user),
):
    order = db.get(Order, order_id)
    
    # Vérifie que la commande existe.
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "ORDER_NOT_FOUND",
                "message": "La commande demandée est introuvable.",
            },
        )
    
    # Vérifie que la commande appartient à l'utilisateur.
    check_order_access(order, current_user)
    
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
