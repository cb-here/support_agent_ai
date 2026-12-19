from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Thread
from sqlalchemy import select, func, update
from app.db.enums import ThreadStatus

async def create_thread(session:AsyncSession, title: str, customer_id: int) -> Thread:
    thread = Thread(title=title, customer_id = customer_id)
    session.add(thread)
    await session.commit()

    return thread

async def get_thread(session: AsyncSession, thread_id: UUID) -> Thread | None:
    stmt = select(Thread).where(Thread.id == thread_id)

    result = await session.execute(stmt)

    return result.scalar_one_or_none()


async def list_threads(session: AsyncSession, limit: int, offset: int, search: str | None = None, status: ThreadStatus | None = None) -> list[Thread]:
    stmt = select(Thread)

    if search:
        stmt = stmt.where(Thread.title.icontains(search, autoescape=True))

    if status:
        stmt = stmt.where(Thread.status == status)

    if status == ThreadStatus.WAITING_FOR_HUMAN:
        stmt = stmt.order_by(
            Thread.handoff_requested_at.asc(),
            Thread.id
        )
    else:
        stmt = stmt.order_by(
            Thread.updated_at.desc(),
            Thread.id
        )

    stmt = stmt.limit(limit).offset(offset)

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

async def request_handoff(
        session: AsyncSession,
        thread_id: UUID
) -> bool:
    stmt = (
        update(Thread)
        .where(Thread.id == thread_id, Thread.status == ThreadStatus.BOT)
        .values(
            status = ThreadStatus.WAITING_FOR_HUMAN,
            updated_at = func.now(),
            handoff_requested_at = func.now()
        )
    )

    result = await session.execute(stmt)

    await session.commit()

    return result.rowcount == 1

async def claim_thread(
        session: AsyncSession,
        thread_id: UUID,
        agent_id: int
) -> bool:
    stmt = (
        update(Thread)
        .where(Thread.id == thread_id, Thread.status == ThreadStatus.WAITING_FOR_HUMAN)
        .values(
            status = ThreadStatus.HUMAN,
            updated_at = func.now(),
            assigned_agent_id = agent_id
        )
    )

    result = await session.execute(stmt)

    await session.commit()

    return result.rowcount == 1

async def release_thread(
        session: AsyncSession,
        thread_id: UUID,
        agent_id: int
) -> bool:
    stmt = (
        update(Thread)
        .where(Thread.id == thread_id, Thread.status == ThreadStatus.HUMAN, Thread.assigned_agent_id == agent_id)
        .values(
            status = ThreadStatus.BOT,
            assigned_agent_id = None,
            handoff_requested_at = None,
            updated_at = func.now()
        )
    )

    result = await session.execute(stmt)

    await session.commit()

    return result.rowcount == 1
    