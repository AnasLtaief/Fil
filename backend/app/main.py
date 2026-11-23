"""Fil prototype API.

Serves the JSON API under /api and, when a built frontend is present in
STATIC_DIR, the React app on every other path.
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .api import admin, auth, cases, insights, me, staff, student, team
from .config import get_settings
from .seed.data import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    if get_settings().seed_on_start:
        seed_if_empty()
    yield


settings = get_settings()
app = FastAPI(
    title="Fil – Student support platform (prototype)",
    description="Student support platform API.",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.allowed_origins.split(",") if o.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)

for router in (auth.router, me.router, student.router, staff.router, cases.router, team.router, insights.router,
               admin.router):
    app.include_router(router, prefix="/api")


static = Path(settings.static_dir)
if static.is_dir() and (static / "index.html").exists():
    app.mount("/assets", StaticFiles(directory=static / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        file = static / path
        if path and file.is_file():
            return FileResponse(file)
        return FileResponse(static / "index.html")
