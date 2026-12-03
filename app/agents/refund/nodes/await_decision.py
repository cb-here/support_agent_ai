from ..state import RefundState
from langgraph.types import interrupt

def await_decision(state: RefundState) -> dict:
    refund_id = state["refund_id"]
    decision = interrupt({
        "refund_id": refund_id
    })

    return {
        "decision": decision
    }

