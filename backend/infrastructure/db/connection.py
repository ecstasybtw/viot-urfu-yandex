from contextlib import asynccontextmanager
import ydb
import fastapi
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine
from sqlalchemy.pool import AsyncAdaptedQueuePool
from config import settings


def create_db_engine() -> AsyncEngine:
    if settings.ydb_anonymous_credentials:
        credentials = ydb.AnonymousCredentials()
    else:
        credentials = ydb.credentials_from_env_variables()

    return create_async_engine(
        settings.ydb_sqlalchemy_url,
        connect_args={'credentials': credentials},
        # The YDB dialect defaults to a synchronous QueuePool.
        poolclass=AsyncAdaptedQueuePool,
    )


@asynccontextmanager
async def lifespan(app: fastapi.FastAPI):
    engine = create_db_engine()
    try:
        async with engine.connect() as connection:
            await connection.execute(text('SELECT 1 AS value;'))

        app.state.db_session_factory = async_sessionmaker(engine, expire_on_commit=False)
        yield
    finally:
        await engine.dispose()
