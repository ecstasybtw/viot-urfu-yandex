from fastapi import Request
from ydb.aio.query import QuerySessionPool


def get_ydb_pool(request: Request) -> QuerySessionPool:
    return request.app.state.ydb_pool
