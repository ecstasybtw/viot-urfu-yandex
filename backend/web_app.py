from pathlib import Path

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from main import app


FRONTEND_DIST = Path(__file__).resolve().parent.parent / 'frontend' / 'dist'
app.mount('/assets', StaticFiles(directory=FRONTEND_DIST / 'assets'), name='frontend-assets')


@app.get('/', include_in_schema=False)
@app.get('/auth/github/callback', include_in_schema=False)
async def frontend() -> FileResponse:
    return FileResponse(
        FRONTEND_DIST / 'index.html',
        headers={'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer'},
    )
