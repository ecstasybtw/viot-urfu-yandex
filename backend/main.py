import fastapi
from infrastructure.db.connection import lifespan
from presentation.api.endpoints import health

app = fastapi.FastAPI(lifespan=lifespan)
app.include_router(health.router)
