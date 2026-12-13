from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt

from app.config import settings
from app.middleware.jwt import (
    create_access_token,
    verify_access_token,
)


def test_create_and_verify_token():
    user_id = uuid4()

    token = create_access_token(user_id, "client")
    payload = verify_access_token(token)

    assert payload is not None
    assert payload["sub"] == str(user_id)
    assert payload["role"] == "client"


def test_invalid_token():
    assert verify_access_token("faux.token.jwt") is None


def test_expired_token():
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(uuid4()),
        "role": "client",
        "iat": now - timedelta(hours=1),
        "exp": now - timedelta(minutes=1),
    }

    token = jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    assert verify_access_token(token) is None


def test_token_with_wrong_secret():
    token = jwt.encode(
        {
            "sub": str(uuid4()),
            "role": "client",
            "iat": datetime.now(timezone.utc),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        "une-autre-cle-secrete",
        algorithm=settings.jwt_algorithm,
    )

    assert verify_access_token(token) is None


def test_invalid_role():
    token = create_access_token(uuid4(), "superadmin")

    assert verify_access_token(token) is None
