import asyncio
from sqlalchemy import text
from infrastructure.db.connection import create_db_engine


async def main() -> None:

    engine = create_db_engine()
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text('SELECT 1 AS value;'))
            print(result.scalar_one())
    finally:
        await engine.dispose()

if __name__ == '__main__':
    asyncio.run(main())
