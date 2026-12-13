from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt
from jwt.exceptions import InvalidTokenError

from app.config import settings


def create_access_token(user_id: UUID, role: str) -> str:
    """
    Génère un JWT signé pour un utilisateur.
    """

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.jwt_access_token_expire_minutes
        ),
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def verify_access_token(token: str) -> dict | None:
    """
    Vérifie la signature et l'expiration du JWT.
    Retourne les claims si le jeton est valide.
    """

    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            options={
                "require": ["sub", "role", "iat", "exp"],
            },
        )

        # Vérifier que le sujet est bien un UUID.
        UUID(payload["sub"])

        # Vérifier que le rôle appartient aux rôles autorisés.
        if payload["role"] not in {"client", "livreur", "admin"}:
            return None

        return payload

    except (InvalidTokenError, ValueError, TypeError, KeyError):
        return None
