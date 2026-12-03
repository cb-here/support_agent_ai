from dataclasses import dataclass
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

@dataclass(frozen=True)
class RefundContext:
    session_factory: async_sessionmaker[AsyncSession]
    
