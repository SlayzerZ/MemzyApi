import hashlib
import json
import uuid

from fastapi import HTTPException
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.payment import Payment
from app.models.idempotency_key import IdempotencyKey
from app.schemas.payment import PaymentResponse


def create_payment(
    db: Session,
    order_id: uuid.UUID,
    payment_method: str,
    idempotency_key: str,
) -> tuple[int, dict]:

    # Empreinte de la demande : une clé ne peut pas être
    # réutilisée avec un contenu différent.
    request_data = {
        "order_id": str(order_id),
        "payment_method": payment_method,
    }

    request_hash = hashlib.sha256(
        json.dumps(request_data, sort_keys=True).encode("utf-8")
    ).hexdigest()

    try:
        # Verrou PostgreSQL associé à la clé.
        # Deux requêtes utilisant la même clé sont sérialisées.
        db.execute(
            text(
                "SELECT pg_advisory_xact_lock(hashtextextended(:key, 0))"
            ),
            {"key": idempotency_key},
        )

        # 1. Vérifier si cette clé a déjà été utilisée.
        existing_key = db.scalar(
            select(IdempotencyKey).where(
                IdempotencyKey.key == idempotency_key
            )
        )

        if existing_key:
            if existing_key.request_hash != request_hash:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "code": "IDEMPOTENCY_KEY_REUSED",
                        "message": (
                            "Cette clé d'idempotence a déjà été utilisée "
                            "avec une autre demande."
                        ),
                    },
                )

            # Restituer exactement la réponse précédente.
            return (
                existing_key.response_status,
                existing_key.response_body,
            )

        # 2. Verrouiller la commande.
        order = db.scalar(
            select(Order)
            .where(Order.id == order_id)
            .with_for_update()
        )

        if not order:
            raise HTTPException(
                status_code=404,
                detail={
                    "code": "ORDER_NOT_FOUND",
                    "message": "Commande introuvable.",
                },
            )

        if order.status == "cancelled":
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "ORDER_CANCELLED",
                    "message": "Une commande annulée ne peut pas être payée.",
                },
            )

        # 3. Empêcher un second paiement.
        if order.payment_status == "paid":
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "ORDER_ALREADY_PAID",
                    "message": "Cette commande a déjà été payée.",
                },
            )

        # 4. Créer le paiement simulé.
        payment = Payment(
            order_id=order.id,
            amount=order.total,
            payment_method=payment_method,
            status="paid",
        )

        db.add(payment)
        order.payment_status = "paid"

        db.flush()
        db.refresh(payment)

        # 5. Préparer et sauvegarder la réponse.
        response_body = PaymentResponse.model_validate(
            payment
        ).model_dump(mode="json")

        idempotency_record = IdempotencyKey(
            key=idempotency_key,
            request_hash=request_hash,
            response_status=201,
            response_body=response_body,
        )

        db.add(idempotency_record)

        # Le paiement et sa clé sont enregistrés ensemble.
        db.commit()

        return 201, response_body

    except Exception:
        db.rollback()
        raise
