from app.db.base import Base
from uuid import UUID, uuid4
from sqlalchemy import String, DateTime, func, CheckConstraint, ForeignKey
from sqlalchemy.orm import mapped_column, Mapped, relationship
from datetime import datetime
from typing import TYPE_CHECKING
from app.db.types import str_enum
from app.db.enums import ThreadStatus

if TYPE_CHECKING:
    from app.db.models.agent import Agent

class Thread(Base):
    __tablename__ = "threads"
    __table_args__ = (
        CheckConstraint(
            "status != 'human' OR assigned_agent_id IS NOT NULL",
            name="ck_threads_status_human_has_assigned_agent"
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    title: Mapped[str] = mapped_column(String(200))
    status: Mapped[ThreadStatus] = mapped_column(
        str_enum(ThreadStatus),
        server_default=ThreadStatus.BOT
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    handoff_requested_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    assigned_agent_id: Mapped[int | None] = mapped_column(
        ForeignKey("agents.id", ondelete="RESTRICT"),
        index=True
    )
    assigned_agent: Mapped["Agent | None"] = relationship(lazy="selectin")
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id", ondelete="RESTRICT"),
        index=True
    )