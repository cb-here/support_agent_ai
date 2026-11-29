from app.llm import get_llm
from ..state import ChatState
from ..prompt import SYSTEM_PROMPT
from langchain_core.messages import SystemMessage, trim_messages
from langchain_core.messages.utils import count_tokens_approximately
from app.agents.support.tools import TOOLS
from langchain_core.messages import HumanMessage

MAX_HISTORY_TOKENS = 4000

async def chat_node(state: ChatState):
    llm = get_llm().bind_tools(TOOLS)

    recent = trim_messages(
        state["messages"],
        strategy="last",
        token_counter=count_tokens_approximately,
        max_tokens=MAX_HISTORY_TOKENS,
        start_on="human"
    )

    if not recent: 
        last_human = max(
            i for i, m in enumerate(state["messages"]) if isinstance(m, HumanMessage)
        )

        recent = state["messages"][last_human:]


    messages = [SystemMessage(content=SYSTEM_PROMPT), *recent]

    response = await llm.ainvoke(messages)

    return {
        "messages": [response] 
    }