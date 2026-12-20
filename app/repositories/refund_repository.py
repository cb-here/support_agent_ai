from datetime import datetime, timezone
from sqlalchemy import update, func, select
from app.db.enums import RefundStatus
from app.db.models import Refund
from sqlalchemy.ext.asyncio import AsyncSession


async def apply_decision(
        session: AsyncSession,
        refund_id: int,
        approved: bool,
        reviewer_id: int,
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
            reviewed_by_agent_id = reviewer_id,
            review_note = note,
            updated_at = func.now()
        )
    )

    result = await session.execute(stmt)
    await session.commit()

    return result.rowcount == 1

async def get_requested_quantity(
        session: AsyncSession,
        order_item_id: int
) -> int:
    stmt = (
        select(func.coalesce(func.sum(Refund.quantity), 0))
        .where(
            Refund.order_item_id == order_item_id,
            Refund.status.in_([RefundStatus.PENDING, RefundStatus.APPROVED])
        )
    )

    result = await session.execute(stmt)

    return result.scalar_one()


async def create_refund(
        session: AsyncSession,
        order_item_id: int,
        quantity: int,
        amount_paise: int,
        reason: str
) -> Refund:

    refund = Refund(
        order_item_id = order_item_id,
        quantity = quantity,
        amount_paise = amount_paise,
        reason = reason
    )

    session.add(refund)
    await session.commit()

    return refund

async def list_refunds(session: AsyncSession, limit: int, offset: int, search: str | None = None, status: RefundStatus | None = None) -> list[Refund]:
    stmt = select(Refund)

    if search:
        stmt = stmt.where(Refund.reason.icontains(search, autoescape=True))

    if status is not None:
        stmt = stmt.where(Refund.status == status)

    stmt = stmt.order_by(
        Refund.created_at.asc()
    ).limit(limit).offset(offset)

    result = await session.execute(stmt)
    return list(result.scalars().all())

async def get_refund(
        session: AsyncSession,
        refund_id: int
) -> Refund | None:

    stmt = select(Refund).where(Refund.id == refund_id)

    result = await session.execute(stmt)

    return result.scalar_one_or_none()