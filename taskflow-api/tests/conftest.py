import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Connection, Engine
from sqlalchemy.orm import Session

from app.database import get_db
from app.main import create_app

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def db_engine(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Engine]:
    url = os.getenv("TEST_DATABASE_URL")
    if url is None:
        database = tmp_path_factory.mktemp("taskflow") / "tests.sqlite3"
        url = f"sqlite:///{database}"
    engine = create_engine(url)
    if engine.dialect.name == "sqlite":

        @event.listens_for(engine, "connect")
        def sqlite_connect(driver_connection, _):
            driver_connection.isolation_level = None
            driver_connection.execute("PRAGMA foreign_keys = ON")

        @event.listens_for(engine, "begin")
        def sqlite_begin(connection):
            connection.exec_driver_sql("BEGIN")

    migration_config = Config(str(ROOT / "alembic.ini"))
    with engine.begin() as connection:
        migration_config.attributes["connection"] = connection
        command.upgrade(migration_config, "head")
    yield engine
    engine.dispose()


@pytest.fixture
def isolated_transaction(db_engine: Engine) -> Iterator[Connection]:
    with db_engine.connect() as connection:
        tx = connection.begin()
        try:
            yield connection
        finally:
            tx.rollback()


@pytest.fixture
def client(isolated_transaction: Connection) -> Iterator[TestClient]:
    service = create_app()

    def session_in_savepoint():
        with Session(
            bind=isolated_transaction, join_transaction_mode="create_savepoint"
        ) as session:
            yield session

    service.dependency_overrides[get_db] = session_in_savepoint
    with TestClient(service) as http:
        yield http
