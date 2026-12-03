from langgraph.graph import START, END, StateGraph
from .state import RefundState
from langgraph.checkpoint.base import BaseCheckpointSaver
from .context import RefundContext
from .nodes import apply_decision, await_decision

def build_refund_graph(checkpointer: BaseCheckpointSaver):
    graph = StateGraph(RefundState, context_schema=RefundContext)

    graph.add_node("await_decision", await_decision)
    graph.add_node("apply_decision", apply_decision)

    graph.add_edge(START, "await_decision")
    graph.add_edge("await_decision", "apply_decision")
    graph.add_edge("apply_decision", END)

    return graph.compile(checkpointer=checkpointer)