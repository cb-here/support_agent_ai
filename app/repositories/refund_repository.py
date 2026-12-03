from datetime import datetime, timezone
from sqlalchemy import update, func
from app.db.enums import RefundStatus
from app.db.models import Refund
from sqlalchemy.ext.asyncio import AsyncSession


async def apply_decision(
        session: AsyncSession,
        refund_id: int,
        approved: bool,
        reviewer: str,
        note: str | None = None
) -> bool:
    
    stmt = (
        update(Refund)
        .where(
            Refund.id == refund_id,
            Refund.status == RefundStatus.PENDING
        )
        .values(
            status = RefundStatus.APPROVED if approved else RefundStatus.REJECTED,
            reviewed_at = datetime.now(timezone.utc),
            reviewed_by = reviewer,
            review_note = note,
            updated_at = func.now()
        )
    )

    result = await session.execute(stmt)
    await session.commit()

    return result.rowcount == 1