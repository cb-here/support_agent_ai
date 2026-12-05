from app.db.base import Base
from uuid import UUID, uuid4
from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import mapped_column, Mapped
from datetime import datetime
from app.db.types import str_enum
from app.db.enums import ThreadStatus

class Thread(Base):
    __tablename__ = "threads"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    title: Mapped[str] = mapped_column(String(200))
    status: Mapped[ThreadStatus] = mapped_column(
        str_enum(ThreadStatus),
        server_default=ThreadStatus.BOT
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())