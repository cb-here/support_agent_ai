from fastapi import APIRouter, Depends
from app.dependencies.chat import get_chatbot, get_refund_graph
from app.dependencies.session import get_session, get_session_factory
from app.dependencies.auth import get_current_customer
from app.services import chat_service
from app.schemas.chat import ChatRequest, ChatResponse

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