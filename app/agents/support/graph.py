from langgraph.graph import StateGraph, START, END
from .state import ChatState
from langgraph.checkpoint.base import BaseCheckpointSaver
from .nodes import chat_node
from .context import AgentContext
from .tools import TOOLS
from langgraph.prebuilt import ToolNode, tools_condition

def build_graph(checkpointer: BaseCheckpointSaver):
    graph = StateGraph(ChatState, context_schema=AgentContext)

    graph.add_node("chat_node", chat_node)
    graph.add_node("tools", ToolNode(TOOLS))

    graph.add_edge(START, "chat_node")
    graph.add_conditional_edges("chat_node", tools_condition)
    graph.add_edge("tools", "chat_node")

    return graph.compile(checkpointer=checkpointer)