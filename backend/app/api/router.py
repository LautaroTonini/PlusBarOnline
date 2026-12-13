from fastapi import APIRouter

from .health import health_router, readiness_router


api_router = APIRouter(prefix="/api")
v1_router = APIRouter(prefix="/v1")

api_router.include_router(health_router)
v1_router.include_router(readiness_router)
api_router.include_router(v1_router)
