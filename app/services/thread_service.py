from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ThreadNotFound, ThreadNotWaiting
from app.repositories import thread_repository
from app.db.models import Thread
from app.db.enums import ThreadStatus

async def get_thread(session: AsyncSession, thread_id: UUID) -> Thread:
    thread = await thread_repository.get_thread(session, thread_id)

    if thread is None:
        raise ThreadNotFound()

    return thread

async def list_threads(
        session: AsyncSession,
        limit: int,
        offset: int,
        search: str | None = None,
        status: ThreadStatus | None = None
) -> list[Thread]:
    return await thread_repository.list_threads(session, limit, offset, search, status)

async def update_thread(session: AsyncSession, thread_id: UUID, updates: dict) -> Thread:
    thread = await thread_repository.update_thread(session, thread_id, updates)

    if thread is None:
        raise ThreadNotFound()

    return thread

async def claim_thread(
        session: AsyncSession,
        thread_id: UUID,
        agent: str
) -> Thread:
    thread = await thread_repository.get_thread(session, thread_id)

    if thread is None:
        raise ThreadNotFound()

    claimed = await thread_repository.claim_thread(
        session,
        thread_id,
        agent
    )

    if not claimed:
        raise ThreadNotWaiting()

    await session.refresh(thread)

    return thread