from langgraph.graph import StateGraph, START, END
from .state import ChatState
from langgraph.checkpoint.base import BaseCheckpointSaver
from .nodes import chat_node

def build_graph(checkpointer: BaseCheckpointSaver):
    graph = StateGraph(ChatState)

    graph.add_node("chat_node", chat_node)

    graph.add_edge(START, "chat_node")
    graph.add_edge("chat_node", END)

    return graph.compile(checkpointer=checkpointer)