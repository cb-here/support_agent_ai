from langgraph.graph import StateGraph, START, END
from .state import ChatState
from langgraph.checkpoint.base import BaseCheckpointSaver
from .nodes import chat_node, handoff_node
from .context import AgentContext
from .tools import TOOLS
from langgraph.prebuilt import ToolNode, tools_condition
from app.agents.support.nodes.check_errors import route_after_tools

def build_graph(checkpointer: BaseCheckpointSaver):
    graph = StateGraph(ChatState, context_schema=AgentContext)

    graph.add_node("chat_node", chat_node)
    graph.add_node("handoff_node", handoff_node)
    graph.add_node("tools", ToolNode(TOOLS, handle_tool_errors="A temporary system error occured. Plese try again after sometime."))

    graph.add_edge(START, "chat_node")
    graph.add_conditional_edges("chat_node", tools_condition)
    graph.add_conditional_edges("tools", route_after_tools)
    graph.add_edge("handoff_node", END)

    return graph.compile(checkpointer=checkpointer)