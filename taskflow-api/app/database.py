"""SQLAlchemy session lifecycle shared by HTTP handlers and tests."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings

_engine = create_engine(settings.database_url, hide_parameters=True, pool_pre_ping=True)
_new_session = sessionmaker(_engine, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    with _new_session() as session:
        yield session


DatabaseSession = Annotated[Session, Depends(get_db)]
