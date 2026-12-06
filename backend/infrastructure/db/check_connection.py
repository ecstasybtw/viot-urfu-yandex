import ydb
from ydb.aio.driver import Driver
from ydb.aio.query import QuerySessionPool
import asyncio
from config import settings


async def main() -> None:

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

        async with QuerySessionPool(driver=driver) as pool:
            result = await pool.execute_with_retries(
                "SELECT 1 AS value"
            )

            print(result)

if __name__ == '__main__':
    asyncio.run(main())
