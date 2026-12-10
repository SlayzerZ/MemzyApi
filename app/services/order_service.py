import uuid
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User, Restaurant, MenuItem, Order, OrderItem, PromoCode


def create_order(
    db: Session,
    restaurant_id: uuid.UUID,
    user_id: uuid.UUID,
    items: list,
    promo_code: str | None = None,
) -> Order:

    # 1. Vérifier l'utilisateur
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "USER_NOT_FOUND",
                "message": "Utilisateur introuvable.",
            },
        )

    # 2. Vérifier le restaurant
    restaurant = db.get(Restaurant, restaurant_id)

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "RESTAURANT_NOT_FOUND",
                "message": "Restaurant introuvable.",
            },
        )

    if not restaurant.is_open:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "RESTAURANT_CLOSED",
                "message": "Le restaurant est actuellement fermé.",
            },
        )

    # 3. Préparer les lignes de commande
    order_items = []
    subtotal = Decimal("0.00")
    processed_menu_items = set()

    for item in items:

        # Éviter les doublons de plats dans une même commande
        if item.menu_item_id in processed_menu_items:
            raise HTTPException(
                status_code=422,
                detail={
                    "code": "DUPLICATE_MENU_ITEM",
                    "message": "Un même plat ne peut apparaître qu'une fois.",
                },
            )

        processed_menu_items.add(item.menu_item_id)

        menu_item = db.scalar(
            select(MenuItem).where(
                MenuItem.id == item.menu_item_id,
                MenuItem.restaurant_id == restaurant_id,
            )
        )

        if menu_item is None:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "MENU_ITEM_NOT_FOUND",
                    "message": "Plat introuvable dans ce restaurant.",
                },
            )

        if not menu_item.is_available:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "MENU_ITEM_UNAVAILABLE",
                    "message": f"Le plat {menu_item.name} est indisponible.",
                },
            )

        unit_price = Decimal(str(menu_item.price))
        quantity = item.quantity

        subtotal += unit_price * quantity

        order_items.append(
            OrderItem(
                id=uuid.uuid4(),
                menu_item_id=menu_item.id,
                name=menu_item.name,
                quantity=quantity,
                unit_price=unit_price,
            )
        )
        
    subtotal = subtotal.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )
    
    # 4. Vérifier et appliquer le code promo
    discount_amount = Decimal("0.00")
    applied_promo_code = None
    promo = None
    
    if promo_code and promo_code.strip():

        normalized_code = promo_code.strip().upper()

        # Verrouiller la ligne pour éviter les utilisations concurrentes.
        promo = db.scalar(
            select(PromoCode)
            .where(PromoCode.code == normalized_code)
            .with_for_update()
        )
        
        if promo is None:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "PROMO_CODE_NOT_FOUND",
                    "message": "Code promo inconnu.",
                },
            )

        now = datetime.now(timezone.utc)
        
        if not promo.is_active:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "PROMO_CODE_INACTIVE",
                    "message": "Ce code promo est désactivé.",
                },
            )
            
        if now < promo.starts_at:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "PROMO_CODE_NOT_STARTED",
                    "message": "Ce code promo n'est pas encore valable.",
                },
            )
            
        if promo.expires_at is not None and now >= promo.expires_at:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "PROMO_CODE_EXPIRED",
                    "message": "Ce code promo a expiré.",
                },
            )
            
        if (
            promo.max_uses is not None
            and promo.uses_count >= promo.max_uses
        ):
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "PROMO_CODE_LIMIT_REACHED",
                    "message": "La limite d'utilisation de ce code promo est atteinte.",
                },
            )
            
        discount_amount = (
            subtotal * promo.discount_percent / Decimal("100")
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        applied_promo_code = promo.code
        
    # 5. Calculer le montant final
    total = subtotal - discount_amount

    # 5. Construire la commande
    order = Order(
        id=uuid.uuid4(),
        user_id=user_id,
        restaurant_id=restaurant_id,
        subtotal=subtotal,
        discount_amount=discount_amount,
        promo_code=applied_promo_code,
        total=total,
        status="pending",
        payment_status="unpaid",
    )

    # 6. Associer les lignes à la commande
    order.items = order_items

    # 7. Enregistrer la commande
    try:
        db.add(order)
        
        # Incrémenter le compteur uniquement si un code promo a été appliqué.
        if promo is not None:
            promo.uses_count += 1
            
        db.commit()
        db.refresh(order)

    except Exception:
        db.rollback()
        raise

    return order
