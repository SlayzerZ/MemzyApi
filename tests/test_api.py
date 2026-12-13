from decimal import Decimal

from app.middleware.jwt import create_access_token
from app.models import User, Restaurant, MenuItem, Order, OrderItem, Payment, IdempotencyKey

def get_auth_headers(user):
    token = create_access_token(user.id, user.role)

    return {
        "Authorization": f"Bearer {token}"
    }

def create_test_data(db):
    user = User(
        first_name="Jean",
        last_name="Dupont",
        email="jean.dupont@example.com",
        phone="0600000000",
        address="Lyon",
        password="azerty",
        role="client"
    )

    restaurant = Restaurant(
        name="Miamzy Restaurant",
        address="Lyon",
        is_open=True,
    )

    db.add_all([user, restaurant])
    db.flush()

    menu_item = MenuItem(
        restaurant_id=restaurant.id,
        name="Burger maison",
        description="Burger de test",
        price=Decimal("12.50"),
        is_available=True,
    )

    db.add(menu_item)
    db.commit()

    return user, restaurant, menu_item


def test_list_orders(client, db_session):
    user, restaurant, menu_item = create_test_data(db_session)
    headers = get_auth_headers(user)
    
    order = Order(
        user_id=user.id,
        restaurant_id=restaurant.id,
        subtotal=Decimal("12.50"),
        discount_amount=Decimal("0.00"),
        promo_code=None,
        total=Decimal("12.50"),
        status="pending",
        payment_status="unpaid",
    )

    db_session.add(order)
    db_session.flush()

    db_session.add(
        OrderItem(
            order_id=order.id,
            menu_item_id=menu_item.id,
            name=menu_item.name,
            quantity=1,
            unit_price=menu_item.price,
        )
    )
    db_session.commit()

    response = client.get("/api/v1/orders",headers=headers)

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert len(response.json()["items"]) == 1
    assert response.json()["limit"] == 20


def test_get_order(client, db_session):
    user, restaurant, menu_item = create_test_data(db_session)
    headers = get_auth_headers(user)

    order = Order(
        user_id=user.id,
        restaurant_id=restaurant.id,
        subtotal=Decimal("12.50"),
        discount_amount=Decimal("0.00"),
        promo_code=None,
        total=Decimal("12.50"),
        status="pending",
        payment_status="unpaid",
    )

    db_session.add(order)
    db_session.flush()

    db_session.add(
        OrderItem(
            order_id=order.id,
            menu_item_id=menu_item.id,
            name=menu_item.name,
            quantity=1,
            unit_price=menu_item.price,
        )
    )
    db_session.commit()

    response = client.get(f"/api/v1/orders/{order.id}", headers=headers)

    assert response.status_code == 200
    assert response.json()["id"] == str(order.id)


def test_create_order(client, db_session):
    user, restaurant, menu_item = create_test_data(db_session)
    headers = get_auth_headers(user)

    response = client.post(
        f"/api/v1/restaurants/{restaurant.id}/orders",
        json={
            "user_id": str(user.id),
            "items": [
                {
                    "menu_item_id": str(menu_item.id),
                    "quantity": 2,
                }
            ],
        },
        headers=headers,
    )

    assert response.status_code == 201
    assert Decimal(response.json()["total"]) == Decimal("25.00")
    assert response.json()["payment_status"] == "unpaid"


def test_get_user(client, db_session):
    user, restaurant, menu_item = create_test_data(db_session)
    headers = get_auth_headers(user)

    response = client.get(f"/api/v1/users/{user.id}", headers=headers)

    assert response.status_code == 200
    assert response.json()["email"] == "jean.dupont@example.com"
    

def create_unpaid_order(db_session):
    user = User(
        first_name="Jean",
        last_name="Dupont",
        email="idempotency@test.com",
        password="mario",
        role="client"
    )

    restaurant = Restaurant(
        name="Miamzy Restaurant",
        address="Paris",
        is_open=True,
    )

    db_session.add_all([user, restaurant])
    db_session.flush()

    order = Order(
        user_id=user.id,
        restaurant_id=restaurant.id,
        subtotal=Decimal("12.50"),
        discount_amount=Decimal("0.00"),
        promo_code=None,
        total=Decimal("12.50"),
        status="pending",
        payment_status="unpaid",
    )

    db_session.add(order)
    db_session.commit()
    db_session.refresh(order)

    return order, user


def test_payment_idempotency_three_requests(client, db_session):
    order, user = create_unpaid_order(db_session)

    headers = {
        **get_auth_headers(user),
        "Idempotency-Key": "test-payment-001"
    }

    payload = {
        "payment_method": "card"
    }

    responses = []

    for _ in range(3):
        response = client.post(
            f"/api/v1/orders/{order.id}/payments",
            json=payload,
            headers=headers,
        )
        responses.append(response)

    # Les trois réponses doivent être identiques.
    assert responses[0].status_code == 201
    assert responses[1].status_code == 201
    assert responses[2].status_code == 201

    assert responses[0].json() == responses[1].json()
    assert responses[1].json() == responses[2].json()

    # Un seul paiement en base.
    payments = (
        db_session.query(Payment)
        .filter(Payment.order_id == order.id)
        .count()
    )

    assert payments == 1

    # Une seule clé enregistrée.
    keys = (
        db_session.query(IdempotencyKey)
        .filter(IdempotencyKey.key == "test-payment-001")
        .count()
    )

    assert keys == 1


def test_payment_same_key_different_payload(client, db_session):
    order, user = create_unpaid_order(db_session)

    headers = {
        **get_auth_headers(user),
        "Idempotency-Key": "test-payment-002"
    }

    first_response = client.post(
        f"/api/v1/orders/{order.id}/payments",
        json={"payment_method": "card"},
        headers=headers,
    )

    second_response = client.post(
        f"/api/v1/orders/{order.id}/payments",
        json={"payment_method": "cash"},
        headers=headers,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409

    assert second_response.json()["detail"]["code"] == (
        "IDEMPOTENCY_KEY_REUSED"
    )

    assert db_session.query(Payment).filter(
        Payment.order_id == order.id
    ).count() == 1


def test_payment_without_idempotency_key(client, db_session):
    order, user = create_unpaid_order(db_session)
    headers = get_auth_headers(user)

    response = client.post(
        f"/api/v1/orders/{order.id}/payments",
        json={"payment_method": "card"},
        headers=headers,
    )

    assert response.status_code == 400

    assert response.json()["detail"]["code"] == (
        "IDEMPOTENCY_KEY_REQUIRED"
    )

    assert db_session.query(Payment).filter(
        Payment.order_id == order.id
    ).count() == 0
