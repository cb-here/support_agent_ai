from fastapi import APIRouter, Query, Depends
from app.dependencies.session import get_session, get_session_factory
from app.dependencies.chat import get_refund_graph
from app.schemas.refund import RefundResponse, RefundDecisionRequest
from app.services import refund_service
from app.db.enums import RefundStatus
from app.dependencies.auth import get_current_agent


router = APIRouter(tags=["Refund"])

@router.get("", response_model=list[RefundResponse])
async def list_refunds(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    search: str | None = Query(None, max_length=200),
    status: RefundStatus | None = None,
    session = Depends(get_session),
    agent = Depends(get_current_agent)
):
    return await refund_service.list_refunds(session, limit, offset, search, status)

@router.post("/{id}/decision", response_model=RefundResponse)
async def decide_refund(
    id: int,
    decision: RefundDecisionRequest,
    session = Depends(get_session),
    session_factory = Depends(get_session_factory),
    refund_graph = Depends(get_refund_graph),
    agent = Depends(get_current_agent)
):
    return await refund_service.decide_refund(
        session,
        refund_graph,
        session_factory,
        refund_id = id,
        decision=decision,
        reviewer_id = agent.id
    )