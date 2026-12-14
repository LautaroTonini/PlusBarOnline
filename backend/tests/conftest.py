from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from app import database


@pytest.fixture
def api_engine(monkeypatch):
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    monkeypatch.setattr(database, "engine", engine)
    config = Config(Path(__file__).resolve().parents[1] / "alembic.ini")
    try:
        command.upgrade(config, "head")
        yield engine
    finally:
        engine.dispose()
