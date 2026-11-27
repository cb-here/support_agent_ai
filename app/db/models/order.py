from sqlalchemy import DateTime, CheckConstraint, ForeignKey, func
from sqlalchemy.orm import mapped_column, Mapped
from datetime import datetime
from app.db.types import str_enum
from app.db.enums import OrderStatus
from app.db.base import Base


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint(
            "status NOT IN ('delivered', 'returned') OR delivered_at IS NOT NULL",
            name="ck_orders_delivered_has_timestamp",
        ),
        CheckConstraint(
            "status NOT IN ('shipped', 'delivered', 'returned') "
            "OR shipped_at IS NOT NULL",
            name="ck_orders_shipped_has_timestamp",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id", ondelete="RESTRICT"),
        index=True,
    )
    status: Mapped[OrderStatus] = mapped_column(
        str_enum(OrderStatus),
        server_default=OrderStatus.PLACED,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    shipped_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )
    delivered_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )