from app.llm import get_llm
from ..state import ChatState
from ..prompt import SYSTEM_PROMPT
from langchain_core.messages import SystemMessage
from app.agents.support.tools import TOOLS

async def chat_node(state: ChatState):
    llm = get_llm().bind_tools(TOOLS)

    messages = [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]

    response = await llm.ainvoke(messages)

    return {
        "messages": [response] 
    }