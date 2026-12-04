from fastapi import APIRouter, Query, Depends
from app.dependencies.session import get_session
from app.schemas.refund import RefundResponse
from app.services import refund_service
from app.db.enums import RefundStatus

router = APIRouter(tags=["Refund"])

@router.get("", response_model=list[RefundResponse])
async def list_refunds(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    search: str | None = Query(None, max_length=200),
    status: RefundStatus | None = None,
    session = Depends(get_session)
):
    return await refund_service.list_refunds(session, limit, offset, search, status)
