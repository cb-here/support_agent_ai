from fastapi import APIRouter
from .routes import health_router

api_router = APIRouter(prefix="/api")

api_router.include_router(router=health_router)