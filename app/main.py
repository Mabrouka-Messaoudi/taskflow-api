from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (register models)
from app.config import settings
from app.database import Base, engine
from app.routers import health, tasks


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)
app.include_router(health.router)
app.include_router(tasks.router)
