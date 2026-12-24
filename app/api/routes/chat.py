import json
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from app.dependencies.chat import get_chatbot, get_refund_graph
from app.dependencies.session import get_session, get_session_factory
from app.dependencies.auth import get_current_customer
from app.services import chat_service
from app.schemas.chat import ChatRequest, ChatResponse
import logging
from app.core.config import settings
from app.utils.customer import get_customer_from_token
from uuid import UUID
from app.repositories import thread_repository

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Chat"])

@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    session = Depends(get_session),
    chatbot = Depends(get_chatbot),
    refund_graph = Depends(get_refund_graph),
    session_factory = Depends(get_session_factory),
    customer = Depends(get_current_customer)
):
    return await chat_service.send_message(
        session=session,
        chatbot=chatbot,
        refund_graph = refund_graph,
        message=request.message,
        thread_id=request.thread_id,
        session_factory=session_factory,
        customer_id=customer.id
    )

def format_sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"

@router.post("/stream")
async def stream(
    request: ChatRequest,
    session = Depends(get_session),
    chatbot = Depends(get_chatbot),
    refund_graph = Depends(get_refund_graph),
    session_factory = Depends(get_session_factory),
    customer = Depends(get_current_customer)
):
    thread = await chat_service.get_or_create_thread(
        session,
        message=request.message,
        thread_id=request.thread_id,
        customer_id=customer.id
    )

    async def event_source():
        try:
            async for item in chat_service.stream_messages(
                session,
                chatbot,
                refund_graph,
                thread=thread,
                message=request.message,
                session_factory=session_factory,
                customer_id=customer.id
            ):
                yield format_sse(item["event"], item["data"])
        except Exception:
            logger.exception("chat stream failed")

            yield format_sse("error", {"detail": "Something went wrong. Please try again"})

    return StreamingResponse(event_source(), media_type="text/event-stream")

@router.websocket("/ws-test")
async def ws_test(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            text = await websocket.receive_text()
            await websocket.send_text(f"echo: {text}")
    except WebSocketDisconnect:
        logger.info("ws-test client disconnected")

@router.websocket("/ws")
async def chat_ws(
    websocket: WebSocket,
    thread_id: str | None = None,
    session_factory = Depends(get_session_factory)
):
    origin = websocket.headers.get("origin")
    token = websocket.cookies.get("customer_token")

    if origin not in settings.allowed_origins:
        await websocket.accept()
        await websocket.close(code=4403)
        return 

    try:
        parsed_id = UUID(thread_id)
    except (TypeError, ValueError):
        parsed_id = None

    thread = None
    customer = None

    async with session_factory() as session:
        customer = await get_customer_from_token(
            session,
            token
        )

        if customer is not None:
            thread = await thread_repository.get_thread(
                session,
                parsed_id
            )

    await websocket.accept()

    if customer is None:
        await websocket.close(code=4401)
        return 

    if thread is None or thread.customer_id != customer.id:
        await websocket.close(code=4404)
        return 

    try:
        while True:
            text = await websocket.receive_text()
            await websocket.send_text(f"{customer.id}: {text}")

    except WebSocketDisconnect:
        logger.info("Customer gone")