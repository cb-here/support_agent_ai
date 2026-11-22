from datetime import datetime
from sqlalchemy import DateTime, String, Enum, func, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base
from app.db.enums import ProductCategory, ProductStatus

class Product(Base):
    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("price_paise >= 0", name="ck_products_price_non_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(50), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[ProductCategory] = mapped_column(
        Enum(
            ProductCategory, 
            native_enum=False,
            length=20, 
            values_callable=lambda e: [m.value for m in e],
            create_constraint=True
        )
    )
    price_paise: Mapped[int]
    status: Mapped[ProductStatus] = mapped_column(
        Enum(
            ProductStatus, 
            native_enum=False,
            length=20, 
            values_callable=lambda e: [m.value for m in e],
            create_constraint=True
        ),
        server_default=ProductStatus.ACTIVE
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )