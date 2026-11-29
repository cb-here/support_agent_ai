from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Product
from app.db.enums import ProductStatus, ProductCategory

async def search_products(session: AsyncSession, search: str = "", category: ProductCategory | None = None, limit: int = 5) -> list[Product]:
    stmt = (
        select(Product)
        .where(Product.status == ProductStatus.ACTIVE)
        .where(Product.name.icontains(search, autoescape=True))
        .order_by(Product.name)
        .limit(limit)
    )

    if category is not None:
        stmt = stmt.where(Product.category == category)

    result = await session.execute(stmt)

    return list(result.scalars().all())