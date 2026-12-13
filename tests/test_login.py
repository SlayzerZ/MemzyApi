from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app as fastapi_app
from app.database import get_db
from app.models import User
from app.config import settings
from app.middleware.password import hash_password
from app.middleware.jwt import verify_access_token


def test_login_success(db_session):
    user = User(
        id=uuid4(),
        first_name="Jean",
        last_name="Dupont",
        email="jean@test.fr",
        password=hash_password("Password123!"),
        role="client",
    )

    db_session.add(user)
    db_session.commit()

    def override_get_db():
        yield db_session

    fastapi_app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(fastapi_app) as client:
            response = client.post(
                "/api/v1/auth/login",
                json={
                    "email": "jean@test.fr",
                    "password": "Password123!",
                },
            )

        assert response.status_code == 200

        data = response.json()

        assert data["token_type"] == "bearer"
        assert data["expires_in"] == settings.jwt_access_token_expire_minutes * 60

        payload = verify_access_token(data["access_token"])

        assert payload is not None
        assert payload["sub"] == str(user.id)
        assert payload["role"] == "client"

    finally:
        fastapi_app.dependency_overrides.clear()


def test_login_wrong_password(db_session):
    user = User(
        id=uuid4(),
        first_name="Jean",
        last_name="Dupont",
        email="jean@test.fr",
        password=hash_password("Password123!"),
        role="client",
    )

    db_session.add(user)
    db_session.commit()

    def override_get_db():
        yield db_session

    fastapi_app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(fastapi_app) as client:
            response = client.post(
                "/api/v1/auth/login",
                json={
                    "email": "jean@test.fr",
                    "password": "MauvaisPassword!",
                },
            )

        assert response.status_code == 401

    finally:
        fastapi_app.dependency_overrides.clear()


def test_login_unknown_email(db_session):
    def override_get_db():
        yield db_session

    fastapi_app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(fastapi_app) as client:
            response = client.post(
                "/api/v1/auth/login",
                json={
                    "email": "inconnu@test.fr",
                    "password": "Password123!",
                },
            )

        assert response.status_code == 401

    finally:
        fastapi_app.dependency_overrides.clear()
