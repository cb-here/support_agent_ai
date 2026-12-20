from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import refund_repository
from app.db.models import Refund
from app.db.enums import RefundStatus
from app.core.exceptions import RefundAlreadyDecided, RefundNotFound
from app.schemas.refund import RefundDecisionRequest
from langgraph.types import Command
from app.agents.refund.context import RefundContext

async def list_refunds(
        session: AsyncSession,
        limit: int,
        offset: int,
        search: str | None = None,
        status: RefundStatus | None = None
) -> list[Refund]:
    return await refund_repository.list_refunds(session, limit, offset, search, status)


async def decide_refund(
        session: AsyncSession,
        refund_graph,
        session_factory,
        refund_id: int,
        decision: RefundDecisionRequest,
        reviewer_id: int
) -> Refund:
    refund = await refund_repository.get_refund(session, refund_id)

    if refund is None:
        raise RefundNotFound()
    
    if refund.status != RefundStatus.PENDING:
        raise RefundAlreadyDecided()

    result = await refund_graph.ainvoke(
        Command(resume={
            "approved": decision.approved,
            "reviewer_id": reviewer_id,
            "note": decision.note
        }),
        config={
            "configurable": {"thread_id": f"refund-{refund_id}"},
        },
        context=RefundContext(session_factory)
    )

    if not result["applied"]:
        raise RefundAlreadyDecided()

    await session.refresh(refund)

    return refund