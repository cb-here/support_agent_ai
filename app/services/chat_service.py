from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.repositories import thread_repository
from app.utils.chat import make_title, generate_runnable_config
from app.core.exceptions import ThreadNotFound
from langchain_core.messages import HumanMessage
from app.agents.support.context import AgentContext

async def send_message(
        session: AsyncSession,
        chatbot,
        refund_graph,
        message: str,
        thread_id: UUID | None,
        session_factory,
) -> dict:
    if thread_id is None:
        thread = await thread_repository.create_thread(session, title=make_title(message))
    else:
        thread = await thread_repository.get_thread(session, thread_id)

        if thread is None:
            raise ThreadNotFound()

        await thread_repository.touch_thread(session, thread)

    response = await chatbot.ainvoke(
        {"messages":  [HumanMessage(content=message)]},
        config=generate_runnable_config(thread.id),
        context=AgentContext(session_factory=session_factory, refund_graph=refund_graph, thread_id=thread.id)
    )

    reply = response["messages"][-1]

    return {
        "reply": reply.content,
        "thread_id": thread.id
    }