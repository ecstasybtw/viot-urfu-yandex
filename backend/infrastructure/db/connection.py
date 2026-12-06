from contextlib import asynccontextmanager
import ydb
import fastapi
from ydb.aio.driver import Driver
from ydb.aio.query import QuerySessionPool
from config import settings


@asynccontextmanager
async def lifespan(app: fastapi.FastAPI):

    if settings.ydb_anonymous_credentials:
        credentials = ydb.AnonymousCredentials()
    else:
        credentials = ydb.credentials_from_env_variables()

    config = ydb.DriverConfig(
        endpoint=settings.ydb_endpoint,
        database=settings.ydb_database,
        credentials=credentials,
    )

    driver = Driver(config)

    async with driver:
        await driver.wait(timeout=10)

        async with QuerySessionPool(driver) as pool:
            app.state.ydb_pool = pool

            yield
