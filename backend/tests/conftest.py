import asyncio
import os

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.infra.database import Base, get_db
from app.main import app
from app.scripts.seed import clear_data, seed_data

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://smartcare:smartcare@localhost:5432/smartcare_test",
)

_db_available: bool | None = None


async def _check_db() -> bool:
    global _db_available
    if _db_available is not None:
        return _db_available
    try:
        probe = create_async_engine(TEST_DATABASE_URL, echo=False)
        async with probe.connect() as conn:
            await conn.execute(text("SELECT 1"))
        await probe.dispose()
        _db_available = True
    except Exception:
        _db_available = False
    return _db_available


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def db_available():
    return asyncio.get_event_loop().run_until_complete(_check_db())


@pytest_asyncio.fixture(scope="session")
async def engine(db_available):
    if not db_available:
        pytest.skip("PostgreSQL not available for integration tests")
    test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)
    yield test_engine
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()


@pytest_asyncio.fixture
async def db_session(engine):
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        await clear_data(session)
        await seed_data(session)
        yield session
        await clear_data(session)


@pytest_asyncio.fixture
async def client(engine):
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db():
        async with session_factory() as db_session:
            yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        await _prepare_db(session_factory)
        yield ac
    app.dependency_overrides.clear()


async def _prepare_db(session_factory):
    async with session_factory() as session:
        await clear_data(session)
        await seed_data(session)


async def login(client: AsyncClient, email: str, password: str = "demo1234") -> str:
    response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]
