from fastapi import FastAPI
from app.core.logging import setup_logging
from app.api import api_router
from app.core.exception_handlers import register_exception_handlers
from contextlib import asynccontextmanager
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from app.core.config import settings
from psycopg.rows import dict_row
from app.agents.support.graph import build_graph
from psycopg_pool import AsyncConnectionPool
from app.db.session import get_engine, get_session_factory
from app.agents.refund.graph import build_refund_graph

@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = get_engine()
    try:
        async with AsyncConnectionPool(
            conninfo=settings.database_url.get_secret_value(),
            max_size=10,
            open=False,
            kwargs={
                "autocommit": True, 
                "prepare_threshold": 0,
                "row_factory": dict_row
            }
        ) as pool:
            checkpointer = AsyncPostgresSaver(pool)
            await checkpointer.setup()
            app.state.chatbot = build_graph(checkpointer=checkpointer)
            app.state.refund_graph = build_refund_graph(checkpointer=checkpointer)
            app.state.session_factory = get_session_factory(engine)
            yield
    finally:
        await engine.dispose()



def create_app() -> FastAPI:
    setup_logging()
    app = FastAPI(
        title="Support Agent AI",
        description="An AI powered support agent api for an electronic store website using fastapi and langgraph.",
        version="1.0.0",
        lifespan=lifespan
    )

    register_exception_handlers(app)

    app.include_router(router=api_router)

    return app

app = create_app()
