import fastapi
from infrastructure.db.connection import lifespan
from presentation.api.endpoints import github_oauth, health

app = fastapi.FastAPI(lifespan=lifespan)
app.include_router(health.router)
app.include_router(github_oauth.router)
