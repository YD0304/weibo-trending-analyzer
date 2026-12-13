from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.db import Snapshot, TrendingEntry
from app.schemas.trending import TrendingEntryOut, SnapshotOut, TopicHistoryPoint

router = APIRouter(prefix="/api/trending", tags=["trending"])


@router.get("/latest", response_model=list[TrendingEntryOut])
async def get_latest(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Snapshot).order_by(desc(Snapshot.collected_at)).limit(1)
    )
    snap = result.scalar_one_or_none()
    if snap is None:
        return []
    result = await db.execute(
        select(TrendingEntry)
        .where(TrendingEntry.snapshot_id == snap.id)
        .order_by(TrendingEntry.rank)
    )
    return result.scalars().all()


@router.get("/snapshots", response_model=list[SnapshotOut])
async def list_snapshots(limit: int = 48, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Snapshot).order_by(desc(Snapshot.collected_at)).limit(limit)
    )
    return result.scalars().all()


@router.get("/topics/{topic_name}", response_model=list[TopicHistoryPoint])
async def topic_history(topic_name: str, limit: int = 96, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(
            Snapshot.collected_at,
            TrendingEntry.rank,
            TrendingEntry.heat_score,
            TrendingEntry.is_anomaly,
            TrendingEntry.anomaly_type,
        )
        .join(Snapshot, TrendingEntry.snapshot_id == Snapshot.id)
        .where(TrendingEntry.topic_name == topic_name)
        .order_by(desc(Snapshot.collected_at))
        .limit(limit)
    )
    rows = result.all()
    return [
        TopicHistoryPoint(
            collected_at=r.collected_at,
            rank=r.rank,
            heat_score=r.heat_score,
            is_anomaly=r.is_anomaly,
            anomaly_type=r.anomaly_type,
        )
        for r in rows
    ]
