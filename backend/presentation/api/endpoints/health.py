from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from presentation.api.dependencies.db_dependencies import get_db_session


router = APIRouter(
    prefix='',
    tags=['',]
)

@router.get('/health/db')
async def check_db_health(
    session: AsyncSession = Depends(get_db_session)
) -> dict:

    await session.execute(text('SELECT 1 AS value;'))

    return {
        'status': 'OK',
    }
