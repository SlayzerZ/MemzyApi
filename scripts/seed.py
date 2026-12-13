import random
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP

from faker import Faker
from sqlalchemy import func, select

from app.middleware.password import hash_password
from app.database import SessionLocal
from app.models import (
    User,
    Restaurant,
    MenuItem,
    Order,
    OrderItem,
    Payment,
    PromoCode,
)


fake = Faker("fr_FR")

TARGET_USERS = 300
TARGET_RESTAURANTS = 20
TARGET_ORDERS = 5000

DISHES = [
    "Burger classique",
    "Burger végétarien",
    "Pizza margherita",
    "Pizza quatre fromages",
    "Salade César",
    "Poulet rôti",
    "Pâtes carbonara",
    "Lasagnes maison",
    "Tacos poulet",
    "Tacos végétarien",
    "Poké bowl saumon",
    "Poké bowl avocat",
    "Curry de légumes",
    "Riz sauté",
    "Fish and chips",
    "Sandwich club",
    "Wrap poulet",
    "Soupe du jour",
    "Frites maison",
    "Fondant au chocolat",
]

STATUSES = ["pending", "confirmed", "preparing", "delivered", "cancelled"]


def count_records(db, model):
    return db.scalar(select(func.count()).select_from(model)) or 0


def create_users(db):
    existing = count_records(db, User)
    missing = max(0, TARGET_USERS - existing)

    if missing == 0:
        print(f"Utilisateurs : {existing} déjà présents.")
        return

    users = []

    for _ in range(missing):
        user_id = uuid.uuid4()
        users.append(
            User(
                id=user_id,
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                email=f"client_{user_id.hex}@example.com",
                phone=fake.phone_number()[:20],
                address=fake.address().replace("\n", ", ")[:255],
                password=hash_password(fake.password()),
                role="client"
            )
        )

    db.add_all(users)
    db.flush()
    print(f"Utilisateurs : {existing + missing} au total.")


def create_spuser(db, role):
    
    user_id = uuid.uuid4()
    password = fake.password()
    user = User(
        id=user_id,
        first_name=fake.first_name(),
        last_name=fake.last_name(),
        email=f"{role}_{user_id.hex}@example.com",
        phone=fake.phone_number()[:20],
        address=fake.address().replace("\n", ", ")[:255],
        password=hash_password(password),
        role=role,
    )
    
    db.add(user)
    db.flush()
    print(f"Nouvel Utilisateur Crée; Rôle : {role}, Password : {password}")


def create_restaurants(db):
    restaurants = list(db.scalars(select(Restaurant)).all())

    missing = max(0, TARGET_RESTAURANTS - len(restaurants))

    for index in range(missing):
        restaurant_id = uuid.uuid4()
        restaurants.append(
            Restaurant(
                id=restaurant_id,
                name=f"{fake.company()} - {index + 1}",
                address=fake.address().replace("\n", ", ")[:255],
                is_open=random.choice([True, True, True, False]),
            )
        )

    db.add_all(restaurants)
    db.flush()

    # Garantit au moins 5 plats par restaurant.
    for restaurant in restaurants:
        existing_dishes = db.scalar(
            select(func.count())
            .select_from(MenuItem)
            .where(MenuItem.restaurant_id == restaurant.id)
        ) or 0

        missing_dishes = max(0, 5 - existing_dishes)

        for _ in range(missing_dishes):
            db.add(
                MenuItem(
                    id=uuid.uuid4(),
                    restaurant_id=restaurant.id,
                    name=random.choice(DISHES),
                    description=fake.sentence(nb_words=10),
                    price=Decimal(str(round(random.uniform(5, 28), 2))),
                    is_available=random.choice([True, True, True, False]),
                )
            )

    db.flush()
    print(f"Restaurants : {len(restaurants)} au total.")

def create_promo_codes(db):
    now = datetime.now(timezone.utc)

    promo_definitions = [
        ("MIAMZY10", Decimal("10.00")),
        ("MIAMZY20", Decimal("20.00")),
        ("WELCOME15", Decimal("15.00")),
    ]

    promo_codes = []

    for code, discount_percent in promo_definitions:
        promo = db.scalar(
            select(PromoCode).where(PromoCode.code == code)
        )

        if promo is None:
            promo = PromoCode(
                id=uuid.uuid4(),
                code=code,
                discount_percent=discount_percent,
                max_uses=None,
                uses_count=0,
                is_active=True,
                starts_at=now - timedelta(days=1),
                expires_at=now + timedelta(days=365),
            )
            db.add(promo)
            db.flush()

        promo_codes.append(promo)

    print(f"Codes promo disponibles : {len(promo_codes)}.")

    return promo_codes

def create_orders(db, promo_codes):
    users = list(db.scalars(select(User)).all())
    restaurants = list(db.scalars(select(Restaurant)).all())

    existing_orders = count_records(db, Order)
    missing_orders = max(0, TARGET_ORDERS - existing_orders)

    if missing_orders == 0:
        print(f"Commandes : {existing_orders} déjà présentes.")
        return

    orders_created = 0

    while orders_created < missing_orders:
        batch_size = min(500, missing_orders - orders_created)
        batch_orders = []
        batch_items = []
        batch_payments = []

        for _ in range(batch_size):
            user = random.choice(users)
            restaurant = random.choice(restaurants)

            dishes = list(
                db.scalars(
                    select(MenuItem).where(
                        MenuItem.restaurant_id == restaurant.id
                    )
                ).all()
            )

            available_dishes = [
                dish for dish in dishes if dish.is_available
            ]

            # Si aucun plat n'est disponible, on prend les plats existants
            # pour conserver des données de test exploitables.
            if not available_dishes:
                available_dishes = dishes

            selected_dishes = random.sample(
                available_dishes,
                k=random.randint(1, min(4, len(available_dishes))),
            )

            order_id = uuid.uuid4()
            items = []
            subtotal = Decimal("0.00")

            # 20 % des commandes bénéficient d'un code promo.
            selected_promo = None

            if promo_codes and random.random() < 0.20:
                eligible_promos = [
                    promo for promo in promo_codes
                    if (
                        promo.is_active
                        and promo.starts_at <= datetime.now(timezone.utc)
                        and (
                            promo.expires_at is None
                            or datetime.now(timezone.utc) < promo.expires_at
                        )
                        and (
                            promo.max_uses is None
                            or promo.uses_count < promo.max_uses
                        )
                    )
                ]

                if eligible_promos:
                    selected_promo = random.choice(eligible_promos)

            for dish in selected_dishes:
                quantity = random.randint(1, 3)
                unit_price = Decimal(str(dish.price))
                subtotal += unit_price * quantity

                items.append(
                    OrderItem(
                        id=uuid.uuid4(),
                        order_id=order_id,
                        menu_item_id=dish.id,
                        name=dish.name,
                        quantity=quantity,
                        unit_price=unit_price,
                    )
                )

            subtotal = subtotal.quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP,
            )

            discount_amount = Decimal("0.00")
            applied_promo_code = None

            if selected_promo is not None:
                discount_amount = (
                    subtotal * selected_promo.discount_percent / Decimal("100")
                ).quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP,
                )

                applied_promo_code = selected_promo.code
                selected_promo.uses_count += 1

            total = subtotal - discount_amount

            status = random.choice(STATUSES)

            # Une commande annulée reste impayée dans ce jeu de données.
            if status == "cancelled":
                payment_status = "unpaid"
            else:
                payment_status = random.choices(
                    ["paid", "unpaid", "failed"],
                    weights=[75, 20, 5],
                    k=1,
                )[0]

            order = Order(
                id=order_id,
                user_id=user.id,
                restaurant_id=restaurant.id,
                subtotal=subtotal,
                discount_amount=discount_amount,
                promo_code=applied_promo_code,
                total=total,
                status=status,
                payment_status=payment_status,
            )

            batch_orders.append(order)
            batch_items.extend(items)

            if payment_status in ("paid", "failed"):
                batch_payments.append(
                    Payment(
                        id=uuid.uuid4(),
                        order_id=order_id,
                        amount=total,
                        payment_method=random.choice(["card", "cash"]),
                        status=payment_status,
                    )
                )

        db.add_all(batch_orders)
        db.add_all(batch_items)
        db.add_all(batch_payments)
        db.flush()

        orders_created += batch_size
        print(
            f"Commandes générées : "
            f"{orders_created}/{missing_orders}"
        )

    print(
        f"Commandes : {existing_orders + orders_created} au total."
    )


def main():
    with SessionLocal() as db:
        try:
            create_users(db)
            create_restaurants(db)
            promo_codes = create_promo_codes(db)
            create_orders(db, promo_codes)
            create_spuser(db, "delivery")
            create_spuser(db, "admin")

            db.commit()
            print("\nSeed terminé avec succès.")

        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    main()