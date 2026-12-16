from dataclasses import dataclass
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from langgraph.graph.state import CompiledStateGraph
from uuid import UUID

@dataclass(frozen=True)
class AgentContext:
    session_factory: async_sessionmaker[AsyncSession]
    refund_graph: CompiledStateGraph
    thread_id: UUID
    customer_id: int