import pytest
from app.models.db import Snapshot, TrendingEntry


async def test_snapshot_creation(db_session):
    snap = Snapshot()
    db_session.add(snap)
    await db_session.commit()
    await db_session.refresh(snap)
    assert snap.id is not None
    assert snap.collected_at is not None


async def test_trending_entry_has_anomaly_defaults(db_session):
    snap = Snapshot()
    db_session.add(snap)
    await db_session.flush()
    entry = TrendingEntry(
        snapshot_id=snap.id,
        rank=1,
        topic_name="话题A",
        heat_score=1_000_000,
        category="娱乐",
        is_breaking=True,
    )
    db_session.add(entry)
    await db_session.commit()
    assert entry.id is not None
    assert entry.is_anomaly == False
    assert entry.anomaly_type is None
    assert entry.z_score is None
