from app.llm import get_llm
from ..state import ChatState
from ..prompt import SYSTEM_PROMPT
from langchain_core.messages import SystemMessage, HumanMessage

async def chat_node(state: ChatState):
    llm = get_llm()

    messages = [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]

    response = await llm.ainvoke(messages)

    return {
        "messages": [response] 
    }