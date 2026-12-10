import uuid

from sqlalchemy import String, Boolean, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    address: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    is_open: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    menu_items: Mapped[list["MenuItem"]] = relationship(
        back_populates="restaurant"
    )

    orders: Mapped[list["Order"]] = relationship(
        back_populates="restaurant"
    )
