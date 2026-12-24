import logging
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from sqlalchemy import text
from sqlalchemy.orm import Session

# Importing the models registers their tables in Base.metadata
from . import models  # noqa: F401
from .core.config import settings
from .db.database import Base, engine, get_db
from .routes import admin_router, getAllUsers_router, login_router, query_router, register_router

logging.basicConfig(
    level=settings.LOG_LEVEL, format="%(asctime)s %(levelname)s %(name)s %(message)s"
)
logger = logging.getLogger("app.requests")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create missing tables, then load the pipeline before the first question
    Base.metadata.create_all(bind=engine)
    query_router.get_pipeline()
    yield


app = FastAPI(title=settings.PROJECT_NAME, version="1.2.0", lifespan=lifespan)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """One line per request, without its content: a question can hold private details."""
    start = time.perf_counter()
    response = await call_next(request)
    logger.info(
        "method=%s path=%s status=%s duration_ms=%.0f",
        request.method, request.url.path, response.status_code, (time.perf_counter() - start) * 1000,
    )
    return response


@app.get("/health", tags=["Health"])
def health(db: Session = Depends(get_db)):
    """The API and its database answer."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "indexed_chunks": query_router.get_pipeline().vector_store.collection.count()}


app.include_router(register_router.router)
app.include_router(login_router.router)
app.include_router(getAllUsers_router.router)
app.include_router(query_router.router)
app.include_router(admin_router.router)
