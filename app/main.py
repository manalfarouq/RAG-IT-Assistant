from contextlib import asynccontextmanager

from fastapi import FastAPI

# Importing the models registers their tables in Base.metadata
from . import models  # noqa: F401
from .db.database import Base, engine
from .routes import getAllUsers_router, login_router, register_router, query_router, admin_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Créer les tables si elles n'existent pas, puis charger le pipeline
    Base.metadata.create_all(bind=engine)
    query_router.get_pipeline()
    yield


# Créer l'application
app = FastAPI(title="RAG IT Assistant", lifespan=lifespan)

# Inclure les routers
app.include_router(register_router.router)
app.include_router(login_router.router)
app.include_router(getAllUsers_router.router)
app.include_router(query_router.router)
app.include_router(admin_router.router)
