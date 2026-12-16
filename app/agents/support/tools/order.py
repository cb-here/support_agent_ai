from langchain.tools import tool, ToolRuntime
from app.agents.support.context import AgentContext
from app.repositories import order_repository

@tool
async def get_order(order_id: int, runtime: ToolRuntime[AgentContext]) -> dict:
    """Look up one order by its order number.

    Use this when the customer asks about the status, items, delivery
    or price of a specific order, e.g. "where is my order 4?".
    Money values are in paise (100 paise = ₹1).
    """
    
    async with runtime.context.session_factory() as session:
        order = await order_repository.get_order(session, order_id, customer_id = runtime.context.customer_id)

        if order is None:
            return {
                "error": "order_not_found", "order_id": order_id
            }

        items = await order_repository.get_order_items(session, order_id)

        return {
            "order_id": order.id,
            "status": order.status.value,
            "placed_at": order.created_at.isoformat(),
            "shipped_at": order.shipped_at.isoformat() if order.shipped_at else None,
            "delivered_at": order.delivered_at.isoformat() if order.delivered_at else None,
            "items": [
                {"order_item_id": i.id, "name": i.name, "quantity": i.quantity, "unit_price_paise": i.unit_price_paise}
                for i in items 
            ],
            "total_paise": sum(i.quantity * i.unit_price_paise for i in items)
        }
