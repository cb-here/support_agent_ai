from app.db.models import Agent 
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

async def get_agent_by_email(
        session: AsyncSession,
        email: str, 
        is_active: bool | None = None
) -> Agent | None:
    stmt = (
        select(Agent)
        .where(Agent.email == email.strip().lower())
    )

    if is_active is not None:
        stmt = stmt.where(Agent.is_active == is_active)

    result = await session.execute(stmt)

    return result.scalar_one_or_none()

async def get_agent_by_id(
        session: AsyncSession,
        agent_id: int,
        is_active: bool | None = None
)  -> Agent | None:
    stmt = (
        select(Agent)
        .where(Agent.id == agent_id)
    )

    if is_active is not None:
        stmt = stmt.where(Agent.is_active == is_active)

    result = await session.execute(stmt)

    return result.scalar_one_or_none()