
from fastapi import APIRouter

from .addresses import address_router
from .admin_products import router as admin_products_router
from .auth import (
    auth_router,
    disabled_registration_router,
    registration_router,
)
from .catalog import catalog_router
from .chat import chat_router
from .health import health_router, readiness_router
from .orders import admin_orders_router, orders_router


def create_api_router(registration_enabled: bool) -> APIRouter:
    api_router = APIRouter(prefix="/api")
    v1_router = APIRouter(prefix="/v1")

    api_router.include_router(health_router)

    v1_router.include_router(readiness_router)
    v1_router.include_router(auth_router)
    v1_router.include_router(address_router)
    v1_router.include_router(catalog_router)
    v1_router.include_router(chat_router)
    v1_router.include_router(admin_products_router)
    v1_router.include_router(orders_router)
    v1_router.include_router(admin_orders_router)

    v1_router.include_router(
        registration_router
        if registration_enabled
        else disabled_registration_router
    )

    api_router.include_router(v1_router)

    return api_router

