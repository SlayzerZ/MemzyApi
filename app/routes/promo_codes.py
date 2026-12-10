from uuid import UUID
from datetime import timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.promo_code import PromoCode
from app.schemas.promo_code import PromoCodeCreate, PromoCodeResponse


router = APIRouter(prefix="/promo-codes", tags=["Promo Codes"])


class PromoCodeStatusUpdate(BaseModel):
    is_active: bool


@router.post(
    "",
    response_model=PromoCodeResponse,
    status_code=201,
)
def create_promo_code(
    promo_data: PromoCodeCreate,
    db: Session = Depends(get_db),
):
    code = promo_data.code.strip().upper()

    if not code:
        raise HTTPException(
            status_code=422,
            detail="Le code promo ne peut pas être vide.",
        )

    if promo_data.expires_at is not None:
        starts_at = promo_data.starts_at
        expires_at = promo_data.expires_at

        if starts_at.utcoffset() is None or expires_at.utcoffset() is None:
            raise HTTPException(
                status_code=422,
                detail="Les dates doivent contenir un fuseau horaire.",
            )

        if expires_at <= starts_at:
            raise HTTPException(
                status_code=422,
                detail="La date d'expiration doit être postérieure au début.",
            )

    if promo_data.starts_at.utcoffset() is None:
        raise HTTPException(
            status_code=422,
            detail="La date de début doit contenir un fuseau horaire.",
        )

    existing = db.scalar(
        select(PromoCode).where(PromoCode.code == code)
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Ce code promo existe déjà.",
        )

    promo = PromoCode(
        code=code,
        discount_percent=promo_data.discount_percent,
        max_uses=promo_data.max_uses,
        uses_count=0,
        is_active=True,
        starts_at=promo_data.starts_at,
        expires_at=promo_data.expires_at,
    )

    try:
        db.add(promo)
        db.commit()
        db.refresh(promo)
        return promo
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Ce code promo existe déjà.",
        )


@router.get("", response_model=list[PromoCodeResponse])
def list_promo_codes(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    statement = (
        select(PromoCode)
        .order_by(PromoCode.created_at.desc(), PromoCode.id.desc())
        .limit(limit)
        .offset(offset)
    )

    return db.scalars(statement).all()


@router.get("/{promo_id}", response_model=PromoCodeResponse)
def get_promo_code(
    promo_id: UUID,
    db: Session = Depends(get_db),
):
    promo = db.get(PromoCode, promo_id)

    if promo is None:
        raise HTTPException(
            status_code=404,
            detail="Code promo introuvable.",
        )

    return promo


@router.patch(
    "/{promo_id}/status",
    response_model=PromoCodeResponse,
)
def update_promo_code_status(
    promo_id: UUID,
    status_data: PromoCodeStatusUpdate,
    db: Session = Depends(get_db),
):
    promo = db.get(PromoCode, promo_id)

    if promo is None:
        raise HTTPException(
            status_code=404,
            detail="Code promo introuvable.",
        )

    promo.is_active = status_data.is_active

    db.commit()
    db.refresh(promo)

    return promo
