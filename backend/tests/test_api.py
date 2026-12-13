import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.main import app
from app.database import get_db
from app.models.db import Base, Snapshot, TrendingEntry

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def api_client():
    engine = create_async_engine(TEST_DB_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session = AsyncSession(engine, expire_on_commit=False)

    async def _override():
        yield session

    app.dependency_overrides[get_db] = _override
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client, session
    app.dependency_overrides.pop(get_db, None)
    await session.close()
    await engine.dispose()


async def test_trending_latest_empty(api_client):
    client, _ = api_client
    resp = await client.get("/api/trending/latest")
    assert resp.status_code == 200
    assert resp.json() == []


async def test_trending_latest_returns_entries(api_client):
    client, session = api_client
    snap = Snapshot()
    session.add(snap)
    await session.flush()
    session.add(TrendingEntry(
        snapshot_id=snap.id, rank=1, topic_name="话题A",
        heat_score=1_000_000, category="娱乐", is_breaking=False,
    ))
    await session.commit()

    resp = await client.get("/api/trending/latest")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["topic_name"] == "话题A"
    assert data[0]["rank"] == 1
