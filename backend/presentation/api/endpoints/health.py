from ydb.aio.query import QuerySessionPool
from fastapi import APIRouter, Depends
from presentation.api.dependencies.db_dependencies import get_ydb_pool


router = APIRouter(
    prefix='',
    tags=['',]
)

@router.get('/health/db')
async def check_db_health(
    pool: QuerySessionPool = Depends(get_ydb_pool)
) -> dict:

    await pool.execute_with_retries(
        "SELECT 1 AS value;"
    )

    return {
        'status': 'OK',
    }
