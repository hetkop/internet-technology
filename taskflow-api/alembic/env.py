"""Run migrations from the CLI or against a test-owned connection."""

from alembic import context
from sqlalchemy import create_engine
from sqlalchemy.engine import Connection
from sqlalchemy.pool import NullPool

from app.config import settings
from app.models import MappingBase


def run(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=MappingBase.metadata)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    context.configure(
        url=settings.database_url,
        literal_binds=True,
        target_metadata=MappingBase.metadata,
    )
    with context.begin_transaction():
        context.run_migrations()
elif connection := context.config.attributes.get("connection"):
    run(connection)
else:
    engine = create_engine(
        settings.database_url, poolclass=NullPool, hide_parameters=True
    )
    try:
        with engine.connect() as connection:
            run(connection)
    finally:
        engine.dispose()
