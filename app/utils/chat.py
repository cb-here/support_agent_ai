from uuid import UUID
from langchain_core.runnables import RunnableConfig

def make_title(message: str) -> str:
    title = " ".join(message.split())
    if not title:
        return "New chat"
    return title[:50].rstrip() + "..." if len(title) > 50 else title


def generate_runnable_config(thread_id: UUID) -> RunnableConfig:
    return {
        "configurable": {
            "thread_id": str(thread_id)
        }
    }
