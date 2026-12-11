"""CRUD expressed as short transactions with SQLAlchemy statements."""

import logging
from collections.abc import Mapping, Sequence

from sqlalchemy import delete, insert, select, update
from sqlalchemy.orm import Session

from app.models import StoredRecord

log = logging.getLogger("taskflow.storage")
ID_RANGE = range(-(2**31), 2**31)


class RecordMissing(LookupError):
    def __init__(self, resource: str, key: int) -> None:
        super().__init__(f"{resource} not found")
        self.resource = resource
        self.key = key


class TableAccess[Row: StoredRecord]:
    def __init__(self, row_type: type[Row], name: str) -> None:
        self.row_type = row_type
        self.name = name

    def all(self, session: Session, **criteria: int | str | None) -> Sequence[Row]:
        filters = {
            field: value for field, value in criteria.items() if value is not None
        }
        if any(
            isinstance(value, int) and value not in ID_RANGE
            for value in filters.values()
        ):
            return ()
        query = select(self.row_type).filter_by(**filters).order_by(self.row_type.id)
        log.debug("Reading %s list with filters %s", self.name, list(filters))
        return session.scalars(query).all()

    def find(self, session: Session, key: int) -> Row:
        row = session.get(self.row_type, self.checked_id(key))
        if row is None:
            raise RecordMissing(self.name, key)
        return row

    def add(self, session: Session, data: Mapping[str, object]) -> Row:
        with session.begin():
            query = insert(self.row_type).values(**data).returning(self.row_type)
            row = session.scalars(query).one()
        log.info("Added %s #%d", self.name, row.id)
        return row

    def change(self, session: Session, key: int, data: Mapping[str, object]) -> Row:
        if not data:
            return self.find(session, key)
        with session.begin():
            query = (
                update(self.row_type)
                .where(self.row_type.id == self.checked_id(key))
                .values(**data)
                .returning(self.row_type)
            )
            row = session.scalars(query).one_or_none()
            if row is None:
                raise RecordMissing(self.name, key)
        log.info("Changed %s #%d", self.name, key)
        return row

    def remove(self, session: Session, key: int) -> None:
        with session.begin():
            query = (
                delete(self.row_type)
                .where(self.row_type.id == self.checked_id(key))
                .returning(self.row_type.id)
            )
            if session.scalar(query) is None:
                raise RecordMissing(self.name, key)
        log.info("Removed %s #%d", self.name, key)

    def checked_id(self, key: int) -> int:
        if key not in ID_RANGE:
            raise RecordMissing(self.name, key)
        return key
