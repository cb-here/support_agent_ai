from app.db.models import Customer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

async def get_customer_by_email(
        session: AsyncSession,
        email: str
) -> Customer | None:
    stmt = (
        select(Customer)
        .where(Customer.email == email.strip().lower())
    )    

    result = await session.execute(stmt)

    return result.scalar_one_or_none()