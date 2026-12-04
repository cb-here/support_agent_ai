from langchain.tools import tool, ToolRuntime
from app.agents.support.context import AgentContext
from app.repositories import refund_repository, order_repository
from app.services import refund_policy
from datetime import datetime, timezone
from app.agents.refund.context import RefundContext

@tool
async def request_refund(
   order_item_id: int,
   quantity: int,
   reason: str,
   runtime: ToolRuntime[AgentContext]     
) -> dict:
    """
Submit a refund request for an item purchased by the customer.

Use this tool when the customer wants to return or get a refund for an item.

Before calling this tool:
- Call get_order first to retrieve the customer's order_item_id.
- Never guess or invent an order_item_id.
- Use the reason in the customer's own words.

The tool:
- Checks whether the order item exists.
- Calculates the quantity already requested.
- Validates refund eligibility.
- Calculates the refund amount in paise.
- Creates a refund request with pending status.

Important:
- A submitted refund request is NOT an approved refund.
- A manager must review and approve or reject the request.
- Never tell the customer that the refund is completed or approved just because this tool returns successfully.
- Tell the customer that their refund request has been submitted and is awaiting review.

Money amounts are represented in paise.
"""

    async with runtime.context.session_factory() as session:
        item = await order_repository.get_order_item_for_refund(
            session=session,
            order_item_id=order_item_id
        )

        # TODO(M6): ownership check — verify this order item belongs to the current customer will implement later

        if item is None:
            return {
                "error": "order_item_not_found", "order_item_id": order_item_id
            }

        already = await refund_repository.get_requested_quantity(
            session=session,
            order_item_id=order_item_id
        )

        error = refund_policy.validate_refund_request(
            status=item.status,
            delivered_at=item.delivered_at,
            quantity_bought=item.quantity,
            quantity_requested=quantity,
            quantity_already_requested=already,
            now=datetime.now(timezone.utc)
        )

        if error:
            return {
                "error": error
            }

        amount_paise = quantity * item.unit_price_paise

        refund = await refund_repository.create_refund(
            session=session,
            order_item_id=order_item_id,
            quantity=quantity,
            amount_paise=amount_paise,
            reason=reason
        )

        await runtime.context.refund_graph.ainvoke(
            {
                "refund_id": refund.id,
                "decision": None,
                "applied": None 
            },
            config={
                "configurable": {"thread_id": f"refund-{refund.id}"}
            }
        )

        return {
            "status": "submitted",
            "refund_id": refund.id,
            "amount_paise": amount_paise
        }