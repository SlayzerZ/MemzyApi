import uuid
from decimal import Decimal
from datetime import datetime

from sqlalchemy import (
    Uuid,
    ForeignKey,
    Numeric,
    String,
    DateTime,
    CheckConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    __table_args__ = (
        CheckConstraint(
            "total >= 0",
            name="ck_orders_total_non_negative"
        ),
        CheckConstraint(
            "status IN ('pending', 'confirmed', 'preparing', 'delivered', 'cancelled')",
            name="ck_orders_status"
        ),
        CheckConstraint(
            "payment_status IN ('unpaid', 'paid', 'failed')",
            name="ck_orders_payment_status"
        ),
        CheckConstraint(
            "subtotal >= 0",
            name="ck_orders_subtotal_non_negative"
        ),
        CheckConstraint(
            "discount_amount >= 0",
            name="ck_orders_discount_non_negative"
        ),
        CheckConstraint(
            "total = subtotal - discount_amount",
            name="ck_orders_total_matches_discount"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("restaurants.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    total: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False
    )

    payment_status: Mapped[str] = mapped_column(
        String(20),
        default="unpaid",
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    
    subtotal: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=0,
    )

    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=0,
    )

    promo_code: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    user: Mapped["User"] = relationship(
        back_populates="orders"
    )

    restaurant: Mapped["Restaurant"] = relationship(
        back_populates="orders"
    )

    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan"
    )

    payment: Mapped["Payment | None"] = relationship(
        back_populates="order",
        uselist=False
    )
