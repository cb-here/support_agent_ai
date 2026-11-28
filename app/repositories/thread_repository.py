from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Thread
from sqlalchemy import select, func

async def create_thread(session:AsyncSession, title: str) -> Thread:
    thread = Thread(title=title)
    session.add(thread)
    await session.commit()

    return thread

async def get_thread(session: AsyncSession, thread_id: UUID) -> Thread | None:
    stmt = select(Thread).where(Thread.id == thread_id)

    result = await session.execute(stmt)

    return result.scalar_one_or_none()


async def list_threads(session: AsyncSession, limit: int, offset: int, search: str | None = None) -> list[Thread]:
    stmt = select(Thread)

    if search:
        stmt = stmt.where(Thread.title.icontains(search, autoescape=True))

    stmt = stmt.order_by(
        Thread.updated_at.desc(), 
        Thread.id
    ).limit(limit).offset(offset)

    result = await session.execute(stmt)
    return list(result.scalars().all())

async def update_thread(session: AsyncSession, thread_id: UUID, updates: dict) -> Thread | None:
    thread = await get_thread(session, thread_id)

    if thread is None:
        return None

    for field, value in updates.items():
        setattr(thread, field, value)

    await session.commit()
    await session.refresh(thread)
    return thread

async def touch_thread(session: AsyncSession, thread: Thread) -> None:
    thread.updated_at = func.now()
    await session.commit()