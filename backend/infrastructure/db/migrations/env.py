import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.engine import Connection
from ydb_sqlalchemy import IsolationLevel
from ydb_sqlalchemy.alembic import YDBImpl  # noqa: F401

from config import settings
from infrastructure.db.base import Base
from infrastructure.db.connection import create_db_engine
from infrastructure.db.models import User  # noqa: F401


config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def render_item(type_, obj, autogen_context):
    if type_ == 'type' and type(obj).__module__.startswith('ydb_sqlalchemy.'):
        autogen_context.imports.add('from ydb_sqlalchemy.sqlalchemy import types as ydb_types')
        return f'ydb_types.{obj!r}'
    return False


def run_migrations_offline() -> None:
    context.configure(
        url=settings.ydb_sqlalchemy_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={'paramstyle': 'named'},
        render_item=render_item,
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        render_item=render_item,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    engine = create_db_engine(isolation_level=IsolationLevel.AUTOCOMMIT)
    try:
        async with engine.connect() as connection:
            await connection.run_sync(do_run_migrations)
    finally:
        await engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
