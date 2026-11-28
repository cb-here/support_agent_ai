from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Customer, Product
from app.db.enums import ProductCategory, ProductStatus

def guard() -> None:
    if settings.app_env != "dev":
        raise SystemExit(f"Refusing to seed: APP_ENV={settings.app_env!r}, must be 'dev'.")

def rupees(amount: int) -> int:
    if not isinstance(amount, int):
        raise TypeError(f"rupees() need an int but got {amount!r}")
    return amount * 100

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

def main() -> None:
    guard()
    engine = create_engine(settings.sqlalchemy_database_url)
    with Session(engine) as session, session.begin():
        wipe(session)
        customers = seed_customers(session) 
        products = seed_products(session)
    print(f"Seeded {len(customers)} customers, {len(products)} products")


if __name__ == "__main__":
    main()