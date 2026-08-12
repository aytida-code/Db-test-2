# FastAPI application factory, router registration, and health endpoints.
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.routers import auth, tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception as exc:  # pragma: no cover - health should still reveal app availability if DB is temporarily down.
        print(f"Database schema initialization warning: {exc}", flush=True)
    yield


app = FastAPI(
    title="TC 1",
    version="0.1.0",
    description="Generate multiplication tables from 1 to 10 and store authenticated user queries.",
    lifespan=lifespan,
)

API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(tables.router, prefix=API_PREFIX)


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", tags=["health"])
async def root() -> dict[str, str]:
    return {"message": "TC 1 API", "docs": "/docs", "health": "/health"}
