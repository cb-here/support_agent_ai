from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import refund_repository
from app.db.models import Refund
from app.db.enums import RefundStatus

async def list_refunds(
        session: AsyncSession,
        limit: int,
        offset: int,
        search: str | None = None,
        status: RefundStatus | None = None
) -> list[Refund]:
    return await refund_repository.list_refunds(session, limit, offset, search, status)
