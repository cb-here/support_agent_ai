from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.repositories import thread_repository
from app.utils.chat import make_title, generate_runnable_config
from app.core.exceptions import ThreadNotFound
from langchain_core.messages import HumanMessage
from app.agents.support.context import AgentContext
from app.db.enums import ThreadStatus
from app.db.models import Thread

WAITING_REPLY = """Thanks! Our support team has your message and will reply soon 🙏"""
CUSTOMER_FACING_NODES = {
    "chat_node", 
    "handoff_node"
}

async def stream_bot_reply(
        chatbot,
        input: str,
        config, 
        context
):
    async for chunk, metadata in chatbot.astream(
        {"messages": [HumanMessage(content=input)]},
        config=config,
        context=context,
        stream_mode="messages"
    ):
        if metadata["langgraph_node"] in CUSTOMER_FACING_NODES and chunk.text:
            yield chunk.text

async def get_or_create_thread(
        session: AsyncSession,
        message: str,
        thread_id: UUID | None,
        customer_id: int
) -> Thread:
    if thread_id is None:
        thread = await thread_repository.create_thread(session, title=make_title(message), customer_id = customer_id)
    else:
        thread = await thread_repository.get_thread(session, thread_id)
    
        if thread is None or thread.customer_id != customer_id:
            raise ThreadNotFound()
    
        await thread_repository.touch_thread(session, thread)

    return thread
    

async def send_message(
        session: AsyncSession,
        chatbot,
        refund_graph,
        message: str,
        thread_id: UUID | None,
        session_factory,
        customer_id: int
) -> dict:
    thread = await get_or_create_thread(session, message, thread_id, customer_id)

    config = generate_runnable_config(thread.id)

    if thread.status != ThreadStatus.BOT:
        await chatbot.aupdate_state(
            config,
            {
                "messages": [HumanMessage(content=message)]
            }
        )

        reply = WAITING_REPLY if thread.status == ThreadStatus.WAITING_FOR_HUMAN else None

        return {
            "reply": reply,
            "thread_id": thread.id,
            "status": thread.status
        }

    parts = []

    async for piece in stream_bot_reply(
        chatbot,
        message,
        config,
        AgentContext(session_factory=session_factory, refund_graph=refund_graph, thread_id=thread.id, customer_id=customer_id)
    ):
        parts.append(piece)

    await session.refresh(thread)

    return {
        "reply": "".join(parts),
        "thread_id": thread.id,
        "status": thread.status
    }

async def stream_messages(
        session: AsyncSession,
        chatbot,
        refund_graph,
        thread: Thread,
        message: str,
        session_factory,
        customer_id: int
):
    config = generate_runnable_config(thread.id)

    yield {
        "event": "start",
        "data": {"thread_id": str(thread.id)}
    }

    if thread.status != ThreadStatus.BOT:
        await chatbot.aupdate_state(config, {'messages': [HumanMessage(content=message)]})

        reply = WAITING_REPLY if thread.status == ThreadStatus.WAITING_FOR_HUMAN else None

        yield {
            "event": "done",
            "data": {"thread_id": str(thread.id), "status": thread.status, "reply": reply}
        }

        return 

    context = AgentContext(
        session_factory=session_factory,
        refund_graph=refund_graph,
        thread_id=thread.id,
        customer_id=customer_id
    )

    parts = []

    async for piece in stream_bot_reply(chatbot, message, config, context):
        parts.append(piece)
        yield {
            "event": "token",
            "data": {"text": piece}
        }

    await session.refresh(thread)

    yield{
        "event": "done",
        "data": {"thread_id": str(thread.id), "status": thread.status, "reply": "".join(parts)}
    }
