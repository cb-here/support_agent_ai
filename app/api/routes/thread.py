from uuid import UUID
from fastapi import APIRouter, Depends, Query
from app.dependencies.session import get_session
from app.schemas.thread import ThreadResponse, ThreadUpdate, ClaimRequest
from app.services import thread_service
from app.db.enums import ThreadStatus

router = APIRouter(tags=["Thread"])

@router.get("", response_model=list[ThreadResponse])
async def list_threads(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    search: str | None = Query(None, max_length=200),
    status: ThreadStatus | None = Query(None),
    session = Depends(get_session)
):
    return await thread_service.list_threads(session, limit, offset, search, status)

@router.get("/{thread_id}", response_model=ThreadResponse)
async def get_thread(
    thread_id: UUID,
    session = Depends(get_session)
):
    return await thread_service.get_thread(session, thread_id)

@router.patch("/{thread_id}", response_model=ThreadResponse)
async def rename_thread(
    thread_id: UUID,
    request: ThreadUpdate,
    session= Depends(get_session),
):
    return await thread_service.update_thread(session, thread_id, {"title": request.title})

@router.post("/{thread_id}/claim", response_model=ThreadResponse)
async def claim_thread(
    thread_id: UUID,
    request: ClaimRequest,
    session = Depends(get_session)
):
    return await thread_service.claim_thread(
        session,
        thread_id,
        agent = request.agent
    )