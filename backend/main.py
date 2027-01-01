import fastapi
from infrastructure.db.connection import lifespan
from presentation.api.endpoints import analytics, auth, github_oauth, health, reports, repositories, repository_data, sync_tasks

app = fastapi.FastAPI(lifespan=lifespan)
app.include_router(health.router)
app.include_router(github_oauth.router)
app.include_router(auth.router)
app.include_router(repositories.router)
app.include_router(repository_data.router)
app.include_router(sync_tasks.router)
app.include_router(analytics.router)
app.include_router(reports.router)
