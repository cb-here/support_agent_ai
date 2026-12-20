from ..state import RefundState
from langgraph.runtime import Runtime
from ..context import RefundContext
from app.repositories import refund_repository

async def apply_decision(
        state: RefundState,
        runtime: Runtime[RefundContext]
) -> dict:
    async with runtime.context.session_factory() as session:
        refund_id = state["refund_id"]

        response = await refund_repository.apply_decision(
            session,
            refund_id=refund_id,
            approved=state["decision"]["approved"],
            reviewer_id=state["decision"]["reviewer_id"],
            note=state["decision"]["note"]
        )

        return {
            "applied": response
        }