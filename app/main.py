import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager

from app.api.routes import router
from app.core.config import settings
from app.core.file_watcher import FileWatcher
from app.core.database import db
from app.api.routes import _process_file_task


@asynccontextmanager
async def lifespan(app: FastAPI):
    watcher = FileWatcher(callback=_process_file_task)
    watcher.start()

    yield

    watcher.stop()


app = FastAPI(
    title="DLsite Audio Tagger",
    description="自动为DLsite音声作品添加元数据标签",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(router, prefix="/api")

static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
async def root():
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "DLsite Audio Tagger API"}


@app.get("/health")
async def health():
    return {"status": "ok"}
