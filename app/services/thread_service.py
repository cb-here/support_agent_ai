from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ThreadNotFound, ThreadNotWaiting, ThreadNotHuman, AgentNotAssigned
from app.repositories import thread_repository
from app.db.models import Thread
from app.db.enums import ThreadStatus
from langchain_core.messages import AIMessage, HumanMessage
from app.schemas.thread import ThreadMessagesResponse, ThreadMessage

HUMAN_AGENT_NAME = "human_agent"
HANDBACK_MESSAGE = (
    "The human agent has left the conversation. The AI assistant is handling this conversation again."
)

async def get_thread(session: AsyncSession, thread_id: UUID) -> Thread:
    thread = await thread_repository.get_thread(session, thread_id)

    if thread is None:
        raise ThreadNotFound()

    return thread

async def list_threads(
        session: AsyncSession,
        limit: int,
        offset: int,
        search: str | None = None,
        status: ThreadStatus | None = None
) -> list[Thread]:
    return await thread_repository.list_threads(session, limit, offset, search, status)

async def update_thread(session: AsyncSession, thread_id: UUID, updates: dict) -> Thread:
    thread = await thread_repository.update_thread(session, thread_id, updates)

    if thread is None:
        raise ThreadNotFound()

    return thread

async def claim_thread(
        session: AsyncSession,
        thread_id: UUID,
        agent_id: int
) -> Thread:
    thread = await thread_repository.get_thread(session, thread_id)

    if thread is None:
        raise ThreadNotFound()

    claimed = await thread_repository.claim_thread(
        session,
        thread_id,
        agent_id
    )

    if not claimed:
        raise ThreadNotWaiting()

    await session.refresh(thread)

    return thread

async def reply_to_thread(
        session: AsyncSession,
        chatbot,
        thread_id: UUID,
        agent_id: int,
        message: str
) -> Thread:
    thread = await thread_repository.get_thread(session, thread_id)

    if thread is None:
        raise ThreadNotFound()

    if thread.status != ThreadStatus.HUMAN:
        raise ThreadNotHuman()

    if thread.assigned_agent_id != agent_id:
        raise AgentNotAssigned()

    await chatbot.aupdate_state(
        {"configurable": {"thread_id": thread.id}},
        {
            "messages": [
                AIMessage(content=message, name=HUMAN_AGENT_NAME)
            ]
        }
    )

    await thread_repository.touch_thread(session, thread)
    await session.refresh(thread)

    return thread

async def release_thread(
        session: AsyncSession,
        chatbot,
        thread_id: UUID,
        agent_id: int,
        message: str | None
) -> Thread:
    thread = await thread_repository.get_thread(
        session,
        thread_id
    )

    if thread is None:
        raise ThreadNotFound()

    if thread.status != ThreadStatus.HUMAN:
        raise ThreadNotHuman()

    if thread.assigned_agent_id != agent_id:
        raise AgentNotAssigned()

    messages = []

    if message:
        messages.append(
            AIMessage(
                content=message,
                name=HUMAN_AGENT_NAME
            )
        )

    messages.append(
        AIMessage(content=HANDBACK_MESSAGE, name=HUMAN_AGENT_NAME),
    )

    await chatbot.aupdate_state(
        {"configurable": {"thread_id": thread.id}},
        {"messages": messages}
    )

    released = await thread_repository.release_thread(
        session,
        thread_id,
        agent_id
    )

    if not released:
        raise ThreadNotHuman()

    await session.refresh(thread)

    return thread

async def _get_thread_messages(
    chatbot,
    thread: Thread,
) -> ThreadMessagesResponse:
    state = await chatbot.aget_state(
        {"configurable": {"thread_id": str(thread.id)}}
    )

    graph_messages = state.values.get("messages", [])

    messages = []

    for msg in graph_messages:
        if not msg.text.strip():
            continue

        if isinstance(msg, HumanMessage):
            role = "customer"

        elif isinstance(msg, AIMessage):
            role = (
                "human_agent"
                if msg.name == HUMAN_AGENT_NAME
                else "bot"
            )

        else:
            continue

        messages.append(
            ThreadMessage(
                role=role,
                content=msg.text
            )
        )

    return ThreadMessagesResponse(
        thread_id=thread.id,
        messages=messages
    )

async def get_thread_messages_for_customer(
        session: AsyncSession,
        chatbot,
        thread_id: UUID,
        customer_id: int
) -> ThreadMessagesResponse:
    thread = await thread_repository.get_thread(
        session,
        thread_id,
    )

    if thread is None or thread.customer_id != customer_id:
        raise ThreadNotFound()

    return await _get_thread_messages(chatbot, thread)        

async def get_thread_messages_for_agent(
        session: AsyncSession,
        chatbot,
        thread_id: UUID
) -> ThreadMessagesResponse:
    thread = await thread_repository.get_thread(
        session,
        thread_id,
    )

    if thread is None:
        raise ThreadNotFound()

    return await _get_thread_messages(chatbot, thread)        