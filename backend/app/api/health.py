from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from ..database import engine


health_router = APIRouter(tags=["Estado"])
readiness_router = APIRouter(tags=["Estado"])


@health_router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@readiness_router.get(
    "/health",
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "MySQL no disponible"}},
)
def readiness() -> dict[str, str]:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Base de datos no disponible",
        ) from None

    return {"status": "ok", "database": "ok"}
