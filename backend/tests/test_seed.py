from unittest.mock import MagicMock

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import OperationalError

from app import seed
from app.models import User


@pytest.mark.parametrize("charset", [None, "utf8mb4"])
def test_only_creates_schema_when_missing(monkeypatch, charset):
    server = MagicMock()
    monkeypatch.setattr(seed, "create_engine", server)
    connection = server.return_value.connect.return_value.__enter__.return_value
    connection.scalar.return_value = charset
    seed.ensure_database()
    assert server.call_args.args[0].database is None
    assert connection.exec_driver_sql.called is (charset is None)
    if charset is None:
        assert "CREATE DATABASE IF NOT EXISTS" in connection.exec_driver_sql.call_args.args[0]
        assert "CHARACTER SET utf8mb4" in connection.exec_driver_sql.call_args.args[0]


def test_reports_missing_create_permission(monkeypatch):
    server = MagicMock()
    monkeypatch.setattr(seed, "create_engine", server)
    connection = server.return_value.connect.return_value.__enter__.return_value
    connection.scalar.return_value = None
    connection.exec_driver_sql.side_effect = OperationalError(None, None, Exception(1044, "denied"))
    with pytest.raises(RuntimeError, match="permiso CREATE"):
        seed.ensure_database()


def test_verifies_migrated_primary_keys_and_checks(api_engine):
    seed.verify_primary_keys_and_checks(inspect(api_engine), User.metadata)
