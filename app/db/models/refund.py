from sqlalchemy import String, DateTime, CheckConstraint, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from datetime import datetime
from app.db.enums import RefundStatus
from app.db.types import str_enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.db.models.agent import Agent

class Refund(Base):
    __tablename__ = "refunds"
    __table_args__ = (
        CheckConstraint(
            "status NOT IN ('approved', 'rejected') OR (reviewed_at IS NOT NULL AND reviewed_by_agent_id IS NOT NULL)",
            name="ck_refunds_reviewed_has_reviewer"
        ),
        CheckConstraint(
            "quantity > 0",
            name="ck_refunds_quantity_positive"
        ),
        CheckConstraint(
            "amount_paise > 0",
            name="ck_refunds_amount_paise_positive"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    order_item_id: Mapped[int] = mapped_column(
        ForeignKey("order_items.id", ondelete="RESTRICT"),
        index=True
    )
    quantity: Mapped[int]
    amount_paise: Mapped[int]
    status: Mapped[RefundStatus] = mapped_column(
        str_enum(RefundStatus),
        server_default=RefundStatus.PENDING
    )
    reason: Mapped[str] = mapped_column(String(500))
    reviewed_by_agent_id: Mapped[int | None] = mapped_column(
        ForeignKey("agents.id", ondelete="RESTRICT")
    )
    reviewed_by_agent: Mapped["Agent | None"] = relationship(lazy="selectin")
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_note: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())