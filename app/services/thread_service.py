from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ThreadNotFound
from app.repositories import thread_repository
from app.db.models import Thread

async def get_thread(session: AsyncSession, thread_id: UUID) -> Thread:
    thread = await thread_repository.get_thread(session, thread_id)

    if thread is None:
        raise ThreadNotFound()

    return thread

async def list_threads(
        session: AsyncSession,
        limit: int,
        offset: int,
        search: str | None = None
) -> list[Thread]:
    return await thread_repository.list_threads(session, limit, offset, search)

async def update_thread(session: AsyncSession, thread_id: UUID, updates: dict) -> Thread:
    thread = await thread_repository.update_thread(session, thread_id, updates)

    if thread is None:
        raise ThreadNotFound()

    return thread

