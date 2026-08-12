# Pytest fixtures for real MySQL-backed FastAPI ASGI tests.
import os
from urllib.parse import unquote

import aiomysql
import pytest
from dotenv import load_dotenv
load_dotenv('.env_0b7c106d-9595-4ce2-b3cc-0b7ff444a228', override=True)

from httpx import ASGITransport, AsyncClient
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.database import Base, get_db
from app.main import app
from app.models import *  # noqa: F401,F403

MAIN_DB_URL = os.getenv("DATABASE_URL", "mysql+aiomysql://root:mysql@mysql:3306/generator_db")
_parts = MAIN_DB_URL.rsplit("/", 1)
TEST_DB_URL = (_parts[0] + "/" + _parts[1] + "_test") if len(_parts) == 2 else MAIN_DB_URL


async def _ensure_mysql_database(db_url: str) -> None:
    url = make_url(db_url)
    if not url.drivername.startswith("mysql"):
        return
    database_name = url.database
    if not database_name:
        return
    conn = await aiomysql.connect(
        host=url.host or "localhost",
        port=url.port or 3306,
        user=unquote(url.username or ""),
        password=unquote(url.password or ""),
        autocommit=True,
    )
    try:
        async with conn.cursor() as cur:
            await cur.execute(f"CREATE DATABASE IF NOT EXISTS `{database_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    finally:
        conn.close()


@pytest.fixture(scope="session")
async def db_engine():
    await _ensure_mysql_database(MAIN_DB_URL)
    await _ensure_mysql_database(TEST_DB_URL)

    main_engine = create_async_engine(MAIN_DB_URL, poolclass=NullPool)
    async with main_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await main_engine.dispose()

    engine = create_async_engine(TEST_DB_URL, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture
async def db_session(db_engine):
    factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
async def auth_headers(client):
    from tests.utils.factories import user_payload

    payload = user_payload()
    register_response = await client.post("/api/v1/auth/register", json=payload)
    assert register_response.status_code == 201, register_response.text
    login_response = await client.post("/api/v1/auth/login", json=payload)
    assert login_response.status_code == 200, login_response.text
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
