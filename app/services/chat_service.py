from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.repositories import thread_repository
from app.utils.chat import make_title, generate_runnable_config
from app.core.exceptions import ThreadNotFound
from langchain_core.messages import HumanMessage
from app.agents.support.context import AgentContext
from app.db.enums import ThreadStatus

WAITING_REPLY = """Thanks! Our support team has your message and will reply soon 🙏"""

async def send_message(
        session: AsyncSession,
        chatbot,
        refund_graph,
        message: str,
        thread_id: UUID | None,
        session_factory,
        customer_id: int
) -> dict:
    if thread_id is None:
        thread = await thread_repository.create_thread(session, title=make_title(message), customer_id = customer_id)
    else:
        thread = await thread_repository.get_thread(session, thread_id)

        if thread is None or thread.customer_id != customer_id:
            raise ThreadNotFound()

        await thread_repository.touch_thread(session, thread)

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

    response = await chatbot.ainvoke(
        {"messages":  [HumanMessage(content=message)]},
        config=config,
        context=AgentContext(session_factory=session_factory, refund_graph=refund_graph, thread_id=thread.id, customer_id=customer_id)
    )

    reply = response["messages"][-1]

    await session.refresh(thread)

    return {
        "reply": reply.text,
        "thread_id": thread.id,
        "status": thread.status
    }