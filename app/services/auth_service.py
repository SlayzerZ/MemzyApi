from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import User
from app.schemas.user import UserRegister
from app.middleware.password import hash_password, verify_password
from app.middleware.jwt import create_access_token


def register_user(db: Session, user_data: UserRegister) -> User:
    email = user_data.email.strip().lower()

    # Vérifier si l'adresse email existe déjà.
    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user is not None:
        raise ValueError("Cette adresse email est déjà utilisée.")

    user = User(
        first_name=user_data.first_name.strip(),
        last_name=user_data.last_name.strip(),
        email=email,
        phone=user_data.phone,
        address=user_data.address,
        password=hash_password(user_data.password),
        role="client",
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    except IntegrityError:
        db.rollback()
        raise ValueError("Cette adresse email est déjà utilisée.")

def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> str | None:

    normalized_email = email.strip().lower()

    user = db.scalar(
        select(User).where(User.email == normalized_email)
    )

    if user is None:
        return None

    if not verify_password(password, user.password):
        return None

    return create_access_token(
        user_id=user.id,
        role=user.role,
    )