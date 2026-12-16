from sqlalchemy import select, Row
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Order, OrderItem, Product

async def get_order(session: AsyncSession, order_id: int, customer_id: int) -> Order | None:
    stmt = (
        select(Order)
        .where(Order.id == order_id, Order.customer_id == customer_id)
    )

    result = await session.execute(stmt)

    return result.scalar_one_or_none()

async def get_order_items(session: AsyncSession, order_id: int):
    stmt = (
        select(Product.name, OrderItem.id, OrderItem.quantity, OrderItem.unit_price_paise)
        .join(Product, Product.id == OrderItem.product_id)
        .where(OrderItem.order_id == order_id)
        .order_by(OrderItem.id)
    )

    result = await session.execute(stmt)

    return result.all()

async def get_order_item_for_refund(
        session: AsyncSession,
        order_item_id: int,
        customer_id: int
) -> Row | None:
    stmt = (
        select(OrderItem.id, OrderItem.quantity, OrderItem.unit_price_paise, Order.status, Order.delivered_at)
        .join(Order, Order.id == OrderItem.order_id)
        .where(OrderItem.id == order_item_id, Order.customer_id == customer_id)
    )

    result = await session.execute(stmt)

    return result.one_or_none()