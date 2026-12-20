import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from app.dependencies.chat import get_chatbot, get_refund_graph
from app.dependencies.session import get_session, get_session_factory
from app.dependencies.auth import get_current_customer
from app.services import chat_service
from app.schemas.chat import ChatRequest, ChatResponse
import logging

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