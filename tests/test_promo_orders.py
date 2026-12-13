from datetime import datetime, timedelta, timezone
from decimal import Decimal
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from fastapi import HTTPException

from app.middleware.jwt import create_access_token
from app.models import User, Restaurant, MenuItem, PromoCode
from app.schemas.order import OrderItemCreate
from app.services.order_service import create_order

def get_auth_headers(user):
    token = create_access_token(user.id, user.role)

    return {
        "Authorization": f"Bearer {token}"
    }

def create_promo_test_data(db_session, max_uses=None, is_active=True):
    user = User(
        first_name="Jean",
        last_name="Dupont",
        email="promo.test@example.com",
        password="promo",
        role="client",
    )

    restaurant = Restaurant(
        name="Miamzy Restaurant",
        address="Lyon",
        is_open=True,
    )

    db_session.add_all([user, restaurant])
    db_session.flush()

    menu_item = MenuItem(
        restaurant_id=restaurant.id,
        name="Burger maison",
        description="Burger de test",
        price=Decimal("12.50"),
        is_available=True,
    )

    promo = PromoCode(
        code="MIAMZY10",
        discount_percent=Decimal("10.00"),
        max_uses=max_uses,
        uses_count=0,
        is_active=is_active,
        starts_at=datetime.now(timezone.utc) - timedelta(days=1),
        expires_at=datetime.now(timezone.utc) + timedelta(days=30),
    )

    db_session.add_all([menu_item, promo])
    db_session.commit()
    db_session.refresh(promo)

    return user, restaurant, menu_item, promo


def create_order_payload(user, menu_item, quantity=2, promo_code=None):
    payload = {
        "user_id": str(user.id),
        "items": [
            {
                "menu_item_id": str(menu_item.id),
                "quantity": quantity,
            }
        ],
    }

    if promo_code is not None:
        payload["promo_code"] = promo_code

    return payload


def test_create_order_without_promo(client, db_session):
    user, restaurant, menu_item, promo = create_promo_test_data(db_session)
    headers = get_auth_headers(user)

    response = client.post(
        f"/api/v1/restaurants/{restaurant.id}/orders",
        json=create_order_payload(user, menu_item),
        headers=headers
    )

    assert response.status_code == 201

    data = response.json()

    assert Decimal(data["subtotal"]) == Decimal("25.00")
    assert Decimal(data["discount_amount"]) == Decimal("0.00")
    assert Decimal(data["total"]) == Decimal("25.00")
    assert data["promo_code"] is None

    db_session.refresh(promo)
    assert promo.uses_count == 0


def test_create_order_with_valid_promo(client, db_session):
    user, restaurant, menu_item, promo = create_promo_test_data(db_session)
    headers = get_auth_headers(user)

    response = client.post(
        f"/api/v1/restaurants/{restaurant.id}/orders",
        json=create_order_payload(user, menu_item, promo_code="MIAMZY10"),
        headers=headers
    )

    assert response.status_code == 201

    data = response.json()

    assert Decimal(data["subtotal"]) == Decimal("25.00")
    assert Decimal(data["discount_amount"]) == Decimal("2.50")
    assert Decimal(data["total"]) == Decimal("22.50")
    assert data["promo_code"] == "MIAMZY10"

    db_session.refresh(promo)
    assert promo.uses_count == 1


def test_create_order_with_unknown_promo(client, db_session):
    user, restaurant, menu_item, promo = create_promo_test_data(db_session)
    headers = get_auth_headers(user)

    response = client.post(
        f"/api/v1/restaurants/{restaurant.id}/orders",
        json=create_order_payload(user, menu_item, promo_code="UNKNOWN"),
        headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "PROMO_CODE_NOT_FOUND"

    db_session.refresh(promo)
    assert promo.uses_count == 0


def test_create_order_with_inactive_promo(client, db_session):
    user, restaurant, menu_item, promo = create_promo_test_data(
        db_session,
        is_active=False,
    )
    headers = get_auth_headers(user)

    response = client.post(
        f"/api/v1/restaurants/{restaurant.id}/orders",
        json=create_order_payload(user, menu_item, promo_code="MIAMZY10"),
        headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "PROMO_CODE_INACTIVE"

    db_session.refresh(promo)
    assert promo.uses_count == 0


def test_promo_max_uses_limit(client, db_session):
    user, restaurant, menu_item, promo = create_promo_test_data(
        db_session,
        max_uses=1,
    )
    headers = get_auth_headers(user)

    payload = create_order_payload(
        user,
        menu_item,
        promo_code="MIAMZY10",
    )

    first_response = client.post(
        f"/api/v1/restaurants/{restaurant.id}/orders",
        json=payload,
        headers=headers
    )

    second_response = client.post(
        f"/api/v1/restaurants/{restaurant.id}/orders",
        json=payload,
        headers=headers
    )

    assert first_response.status_code == 201

    assert second_response.status_code == 409
    assert second_response.json()["detail"]["code"] == (
        "PROMO_CODE_LIMIT_REACHED"
    )

    db_session.refresh(promo)
    assert promo.uses_count == 1


def test_create_order_with_promo_not_started(client, db_session):
    user, restaurant, menu_item, promo = create_promo_test_data(db_session)
    headers = get_auth_headers(user)

    promo.starts_at = datetime.now(timezone.utc) + timedelta(days=1)
    db_session.commit()

    response = client.post(
        f"/api/v1/restaurants/{restaurant.id}/orders",
        json=create_order_payload(user, menu_item, promo_code="MIAMZY10"),
        headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "PROMO_CODE_NOT_STARTED"

    db_session.refresh(promo)
    assert promo.uses_count == 0


def test_create_order_with_expired_promo(client, db_session):
    user, restaurant, menu_item, promo = create_promo_test_data(db_session)
    headers = get_auth_headers(user)

    promo.expires_at = datetime.now(timezone.utc) - timedelta(days=1)
    db_session.commit()

    response = client.post(
        f"/api/v1/restaurants/{restaurant.id}/orders",
        json=create_order_payload(user, menu_item, promo_code="MIAMZY10"),
        headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "PROMO_CODE_EXPIRED"

    db_session.refresh(promo)
    assert promo.uses_count == 0


def test_promo_max_uses_with_concurrent_orders(
    db_session,
    independent_session_factory,
):
    user, restaurant, menu_item, promo = create_promo_test_data(
        db_session,
        max_uses=1,
    )

    # Les deux threads attendent avant de lancer leur commande.
    barrier = Barrier(2)

    def place_order():
        db = independent_session_factory()

        try:
            barrier.wait(timeout=10)

            order = create_order(
                db=db,
                restaurant_id=restaurant.id,
                user_id=user.id,
                items=[
                    OrderItemCreate(
                        menu_item_id=menu_item.id,
                        quantity=1,
                    )
                ],
                promo_code="MIAMZY10",
            )

            return 201, order.id

        except HTTPException as exc:
            return exc.status_code, exc.detail["code"]

        finally:
            db.close()

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(place_order),
            executor.submit(place_order),
        ]

        results = [future.result(timeout=30) for future in futures]

    statuses = sorted(result[0] for result in results)

    # Une seule commande doit être acceptée.
    assert statuses == [201, 409]

    # Le code promo ne doit avoir été utilisé qu'une seule fois.
    db_session.refresh(promo)
    assert promo.uses_count == 1
