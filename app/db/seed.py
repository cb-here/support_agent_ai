from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Customer

def guard() -> None:
    if settings.app_env != "dev":
        raise SystemExit(f"Refusing to seed: APP_ENV={settings.app_env!r}, must be 'dev'.")


def wipe(session: Session) -> None:
    session.execute(text(
        "TRUNCATE order_items, orders, products, customers RESTART IDENTITY"
    ))


def seed_customers(session: Session) -> list[Customer]:
    customers = [
        Customer(name="Priya Vishwakarma", email="cbhere42+90@gmail.com", phone="9044513593"),
        Customer(name="Pushpa Vishwakarma", email="cbhere42+91@gmail.com", phone="9044513593"),
        Customer(name="Chandrabhushan Vishwakarma", email="cbhere42+92@gmail.com", phone=None)
    ]

    session.add_all(customers)
    session.flush()

    return customers

def main() -> None:
    guard()
    engine = create_engine(settings.sqlalchemy_database_url)
    with Session(engine) as session, session.begin():
        wipe(session)
        customers = seed_customers(session) 
    print(f"Seeded {len(customers)} customers.")


if __name__ == "__main__":
    main()