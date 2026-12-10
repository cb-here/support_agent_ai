from langchain_core.messages import ToolMessage, AIMessage, SystemMessage, trim_messages, HumanMessage
from app.services.thread_service import HUMAN_AGENT_NAME
from app.agents.support.state import ChatState
from langgraph.runtime import Runtime
from app.agents.support.context import AgentContext
from app.llm import get_llm
from langchain_core.messages.utils import count_tokens_approximately
from .chat_node import MAX_HISTORY_TOKENS
from ..prompt import SYSTEM_PROMPT
from app.repositories import thread_repository
from typing import Literal

MAX_CONSECUTIVE_TOOL_ERRORS = 3

HANDOFF_FALLBACK_TEXT = (
    "We're having technical trouble, so I've connected you to our support team 🙏"
)

HANDOFF_FAILED_TEXT = (
    "We're experiencing a technical issue right now. "
    "Please try again later."
)

# One-time instruction for the handoff reply. Sent to the LLM only, never saved in state.
HANDOFF_INSTRUCTION = (
    "Our tools are failing, so this conversation has been forwarded to a human support agent. "
    "Tell the customer this briefly, in the same language and script they use. "
    "Do not share technical details and do not promise a response time."
)

# What the LLM sees in a ToolMessage when a tool raises an exception (used by ToolNode).
TOOL_ERROR_MESSAGE = (
    "A temporary system error occurred while running this tool. "
    "Apologise briefly and do not share technical details."
)

def count_trailing_tool_errors(messages) -> int: 
    count = 0

    for msg in reversed(messages):

        if isinstance(msg, AIMessage):
            if msg.name == HUMAN_AGENT_NAME:
                break
        
        if isinstance(msg, ToolMessage):
            if msg.status == "error":
                count +=1
            elif msg.status == "success":
                break

    return count

def route_after_tools(state: ChatState) -> Literal["chat_node", "handoff_node"]:
    messages = state["messages"]

    count = count_trailing_tool_errors(messages)

    if count >= MAX_CONSECUTIVE_TOOL_ERRORS:
        return "handoff_node"

    else:
        return "chat_node"


async def handoff_node(
        state: ChatState,
        runtime: Runtime[AgentContext]
):

    async with runtime.context.session_factory() as session:
        try:
            await thread_repository.request_handoff(
                    session,
                    runtime.context.thread_id
            )
        except Exception:
            response = AIMessage(
                content=HANDOFF_FAILED_TEXT
            )

            return {
                "messages": [response]
            }
        
    llm = get_llm()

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

    messages = [SystemMessage(SYSTEM_PROMPT), *recent, SystemMessage(HANDOFF_INSTRUCTION)]

    try:
        response = await llm.ainvoke(messages)
    except Exception:
        response = AIMessage(content=HANDOFF_FALLBACK_TEXT)
    

    return {
        "messages": [response] 
    }