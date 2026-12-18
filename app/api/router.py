from fastapi import APIRouter
from .routes import (
    health_router,
    thread_router,
    chat_router,
    refund_router,
    auth_router,
    agent_auth_router
)

api_router = APIRouter(prefix="/api")

api_router.include_router(router=health_router)
api_router.include_router(prefix="/thread",  router=thread_router)
api_router.include_router(prefix="/chat",  router=chat_router)
api_router.include_router(prefix="/refund", router=refund_router)
api_router.include_router(prefix="/auth", router=auth_router)
api_router.include_router(prefix="/agent/auth", router=agent_auth_router)