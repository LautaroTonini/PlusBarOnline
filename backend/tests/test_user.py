from datetime import date, datetime
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import database
from app.models import User


@pytest.fixture
def session(monkeypatch):
    engine = create_engine("sqlite://")
    monkeypatch.setattr(database, "engine", engine)
    config = Config(Path(__file__).resolve().parents[1] / "alembic.ini")
    try:
        command.upgrade(config, "head")
        with Session(engine) as session:
            yield session
    finally:
        engine.dispose()


@pytest.fixture
def user_details():
    return {
        "first_name": "Inés",
        "last_name": "Pérez",
        "email": "ines@example.test",
        "password_hash": "$scrypt$test-fixture",
        "birth_date": date(1996, 5, 20),
    }


def test_persists_user_with_generated_defaults(session, user_details):
    user = User(**user_details)
    session.add(user)
    session.commit()
    user_id = user.id
    session.expunge(user)

    stored_user = session.get(User, user_id)
    assert user_id > 0
    assert {field: getattr(stored_user, field) for field in user_details} == user_details
    assert stored_user.is_active is True
    assert isinstance(stored_user.created_at, datetime)
    assert isinstance(stored_user.updated_at, datetime)


def test_rejects_duplicate_email(session, user_details):
    session.add(User(**user_details))
    session.flush()
    session.add(User(**{**user_details, "first_name": "Ana"}))

    with pytest.raises(IntegrityError, match="users.email"):
        session.flush()


@pytest.mark.parametrize("field", ["first_name", "last_name", "email", "password_hash", "birth_date"])
def test_requires_user_details(session, user_details, field):
    del user_details[field]
    session.add(User(**user_details))

    with pytest.raises(IntegrityError, match=rf"users\.{field}"):
        session.flush()


def test_updates_timestamp_when_user_changes(session, user_details):
    initial_timestamp = datetime(2000, 1, 1)
    user = User(**user_details, created_at=initial_timestamp, updated_at=initial_timestamp)
    session.add(user)
    session.flush()

    user.is_active = False
    session.commit()

    assert user.is_active is False
    assert user.updated_at > initial_timestamp
    assert user.created_at == initial_timestamp
