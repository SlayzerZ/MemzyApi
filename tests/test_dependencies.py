from uuid import uuid4

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.database import get_db
from app.models import User
from app.middleware.dependencies import (
    get_current_user,
    require_roles,
)
from app.middleware.jwt import create_access_token


def create_test_app():
    app = FastAPI()

    @app.get("/me")
    def me(
        user: User = Depends(get_current_user),
    ):
        return {
            "id": str(user.id),
            "role": user.role,
        }

    @app.get("/admin")
    def admin(
        user: User = Depends(require_roles("admin")),
    ):
        return {"message": "Accès autorisé"}

    return app


def test_authenticated_user(db_session):
    user = User(
        id=uuid4(),
        first_name="Jean",
        last_name="Dupont",
        email="jean@test.fr",
        password="hash_test",
        role="client",
    )
    db_session.add(user)
    db_session.commit()

    app = create_test_app()

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    token = create_access_token(user.id, user.role)

    with TestClient(app) as client:
        response = client.get(
            "/me",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 200
    assert response.json()["id"] == str(user.id)
    assert response.json()["role"] == "client"


def test_missing_token():
    app = create_test_app()

    with TestClient(app) as client:
        response = client.get("/me")

    assert response.status_code == 401


def test_admin_route_forbidden_for_client(db_session):
    user = User(
        id=uuid4(),
        first_name="Jean",
        last_name="Dupont",
        email="client@test.fr",
        password="hash_test",
        role="client",
    )
    db_session.add(user)
    db_session.commit()

    app = create_test_app()

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    token = create_access_token(user.id, user.role)

    with TestClient(app) as client:
        response = client.get(
            "/admin",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 403
