from uuid import UUID
from fastapi import APIRouter, Depends, Query
from app.dependencies.session import get_session
from app.dependencies.auth import get_current_customer, get_current_agent
from app.schemas.thread import ThreadResponse, ThreadUpdate, AgentReplyRequest, ReleaseRequest, ThreadMessagesResponse
from app.services import thread_service
from app.db.enums import ThreadStatus
from app.dependencies.chat import get_chatbot

router = APIRouter(tags=["Thread"])

@router.get("", response_model=list[ThreadResponse])
async def list_threads(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    search: str | None = Query(None, max_length=200),
    status: ThreadStatus | None = Query(None),
    session = Depends(get_session),
    agent = Depends(get_current_agent)
):
    return await thread_service.list_threads(session, limit, offset, search, status)

@router.get("/{thread_id}", response_model=ThreadResponse)
async def get_thread(
    thread_id: UUID,
    session = Depends(get_session),
    agent = Depends(get_current_agent)
):
    return await thread_service.get_thread(session, thread_id)

@router.patch("/{thread_id}", response_model=ThreadResponse)
async def rename_thread(
    thread_id: UUID,
    request: ThreadUpdate,
    session= Depends(get_session),
    agent = Depends(get_current_agent)
):
    return await thread_service.update_thread(session, thread_id, {"title": request.title})

@router.post("/{thread_id}/claim", response_model=ThreadResponse)
async def claim_thread(
    thread_id: UUID,
    session = Depends(get_session),
    agent = Depends(get_current_agent)
):
    return await thread_service.claim_thread(
        session,
        thread_id,
        agent_id = agent.id
    )

@router.post("/{thread_id}/reply", response_model=ThreadResponse)
async def reply_to_thread(
    thread_id: UUID,
    request: AgentReplyRequest,
    session = Depends(get_session),
    chatbot = Depends(get_chatbot),
    agent = Depends(get_current_agent)
):
    return await thread_service.reply_to_thread(
        session,
        chatbot,
        thread_id,
        agent_id = agent.id,
        message=request.message
    )

@router.post("/{thread_id}/release", response_model=ThreadResponse)
async def release_thread(
    thread_id: UUID,
    request: ReleaseRequest,
    session = Depends(get_session),
    chatbot = Depends(get_chatbot),
    agent = Depends(get_current_agent)
):
    return await thread_service.release_thread(
        session,
        chatbot,
        thread_id,
        agent_id=agent.id,
        message = request.message
    )

@router.get("/{thread_id}/messages", response_model=ThreadMessagesResponse)
async def get_thread_messages(
    thread_id: UUID,
    session = Depends(get_session),
    chatbot = Depends(get_chatbot),
    customer = Depends(get_current_customer)
):
    return await thread_service.get_thread_messages_for_customer(
        session,
        chatbot,
        thread_id,
        customer_id = customer.id
    )

@router.get("/agent/{thread_id}/messages", response_model=ThreadMessagesResponse)
async def get_thread_messages_for_agent(
    thread_id: UUID,
    session = Depends(get_session),
    chatbot = Depends(get_chatbot),
    agent = Depends(get_current_agent)
):
    return await thread_service.get_thread_messages_for_agent(
        session,
        chatbot,
        thread_id
    )