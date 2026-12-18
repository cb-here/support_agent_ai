from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Customer, Product
from app.db.enums import ProductCategory, ProductStatus
from datetime import datetime, timedelta, timezone
from app.core.policy import RETURN_WINDOW_DAYS
from app.db.enums import OrderStatus
from app.db.models import Order, OrderItem
from app.core.security import hash_password
from app.db.models import Agent


def guard() -> None:
    if settings.app_env != "dev":
        raise SystemExit(f"Refusing to seed: APP_ENV={settings.app_env!r}, must be 'dev'.")

    if settings.dev_password == None:
        raise SystemExit(f"Refusing to seed because dev password not set in .env");

def rupees(amount: int) -> int:
    if not isinstance(amount, int):
        raise TypeError(f"rupees() need an int but got {amount!r}")
    return amount * 100

def wipe(session: Session) -> None:
    session.execute(text(
        "TRUNCATE order_items, orders, products, customers, refunds, threads, agents RESTART IDENTITY"
    ))

def days_ago(n: float) -> datetime:
    return datetime.now(timezone.utc) - timedelta(days=n)


def make_order(session, customer, status, items, *, placed, shipped=None, delivered=None) -> Order:
    """items = [(product, quantity, unit_price_paise or None → current price)]"""
    order = Order(
        customer_id=customer.id,
        status=status,
        created_at=days_ago(placed),
        shipped_at=days_ago(shipped) if shipped is not None else None,
        delivered_at=days_ago(delivered) if delivered is not None else None,
    )
    session.add(order)
    session.flush()  # need order.id for the items
    session.add_all(
        OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=qty,
            unit_price_paise=price if price is not None else product.price_paise,
        )
        for product, qty, price in items
    )
    return order


def seed_customers(session: Session) -> list[Customer]:
    dev_password = settings.dev_password.get_secret_value()

    customers = [
        Customer(name="Priya Vishwakarma", email="cbhere42+90@gmail.com", phone="9044513593", password_hash=hash_password(dev_password)),
        Customer(name="Pushpa Vishwakarma", email="cbhere42+91@gmail.com", phone="9044513593", password_hash=hash_password(dev_password)),
        Customer(name="Chandrabhushan Vishwakarma", email="cbhere42+92@gmail.com", phone=None, password_hash=hash_password(dev_password))
    ]

    session.add_all(customers)
    session.flush()

    return customers

def seed_agents(session: Session) -> list[Agent]:
    dev_password = settings.dev_password.get_secret_value()

    agents = [
        Agent(name="Rahul Verma", email =  "cbv934@gmail.com", password_hash = hash_password(dev_password)),
        Agent(name="Suresh Prasad", email = "cbv934+0@gmail.com", password_hash = hash_password(dev_password))
    ]
    session.add_all(agents)
    session.flush()

    return agents

def seed_products(session: Session) -> dict[str, Product]:
    products = [
        Product(sku="PHN-GALAXY-A55", name="Samsung Galaxy A55 5G (8GB/128GB)",
                category=ProductCategory.PHONE, price_paise=rupees(39999)),
        Product(sku="LAP-IDEAPAD-SLIM3", name="Lenovo IdeaPad Slim 3 (i5, 16GB/512GB)",
                category=ProductCategory.LAPTOP, price_paise=rupees(54990)),
        Product(sku="AUD-AIRDOPES-141", name="boAt Airdopes 141 Earbuds",
                category=ProductCategory.AUDIO, price_paise=rupees(1499)),  
        Product(sku="ACC-CHARGER-65W", name="65W USB-C Fast Charger",
                category=ProductCategory.ACCESSORY, price_paise=rupees(799)),
        Product(sku="WRB-FITBAND-5", name="Smart Fitness Band 5",
                category=ProductCategory.WEARABLE, price_paise=rupees(2499)),
        Product(sku="AUD-WIRED-MIC", name="Wired Earphones with Mic",
                category=ProductCategory.AUDIO, price_paise=rupees(399),
                status=ProductStatus.INACTIVE),
    ]

    session.add_all(products)
    session.flush()

    return {
        p.sku: p for p in products
    }


def seed_orders(session, customers, products) -> list[Order]:
    c1, c2, c3 = customers
    p = products
    W = RETURN_WINDOW_DAYS
    D = OrderStatus
    return [
        make_order(session, c1, D.DELIVERED,
                   [(p["AUD-AIRDOPES-141"], 1, rupees(1999)), (p["ACC-CHARGER-65W"], 1, None)],
                   placed=6, shipped=4, delivered=2),
        make_order(session, c1, D.DELIVERED, [(p["PHN-GALAXY-A55"], 1, None)],
                   placed=245, shipped=243, delivered=240),
        make_order(session, c2, D.DELIVERED, [(p["WRB-FITBAND-5"], 1, None)],
                   placed=W + 3, shipped=W + 2, delivered=W - 1 / 24),
        make_order(session, c2, D.SHIPPED, [(p["LAP-IDEAPAD-SLIM3"], 1, None)],
                   placed=3, shipped=2),
        make_order(session, c3, D.PLACED, [(p["ACC-CHARGER-65W"], 2, None)],
                   placed=0),
        make_order(session, c3, D.DELIVERED, [(p["AUD-WIRED-MIC"], 1, None)],
                   placed=65, shipped=63, delivered=60),
        make_order(session, c1, D.CANCELLED, [(p["WRB-FITBAND-5"], 1, None)],
                   placed=10),
    ]

def main() -> None:
    guard()
    engine = create_engine(settings.sqlalchemy_database_url)
    with Session(engine) as session, session.begin():
        wipe(session)
        customers = seed_customers(session) 
        products = seed_products(session)
        orders = seed_orders(session, customers, products)
        agents = seed_agents(session)
    print(f"Seeded {len(customers)} customers, {len(products)} products, {len(orders)} orders, {len(agents)} agents")


if __name__ == "__main__":
    main()