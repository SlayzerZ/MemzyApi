import uuid

from sqlalchemy import CheckConstraint, String
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"
    
    __table_args__ = (
        CheckConstraint(
            "role IN ('client', 'delivery', 'admin')",
            name="ck_users_role"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    phone: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    address: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    
    password: Mapped[str | None] = mapped_column(
        String(255),
        nullable=False
    )
    
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="client",
        server_default="client"
    )

    orders: Mapped[list["Order"]] = relationship(
        back_populates="user"
    )
