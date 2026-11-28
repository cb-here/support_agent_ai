from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Order, OrderItem, Product

async def get_order(session: AsyncSession, order_id: int) -> Order | None:
    return await session.get(Order, order_id)

async def get_order_items(session: AsyncSession, order_id: int):
    stmt = (
        select(Product.name, OrderItem.quantity, OrderItem.unit_price_paise)
        .join(Product, Product.id == OrderItem.product_id)
        .where(OrderItem.order_id == order_id)
        .order_by(OrderItem.id)
    )

    result = await session.execute(stmt)

    return result.all()