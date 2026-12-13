from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from datetime import datetime

from app.database import get_db
from app.models.db import Snapshot, TrendingEntry
from app.ml.anomaly import detect_anomalies
from app.ml.forecast import run_forecast

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


class ForecastPoint(BaseModel):
    ds: datetime
    yhat: float
    yhat_lower: float
    yhat_upper: float


@router.get("/forecast/{topic_name}", response_model=list[ForecastPoint])
async def forecast(topic_name: str, periods: int = 16, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Snapshot.collected_at, TrendingEntry.heat_score)
        .join(Snapshot, TrendingEntry.snapshot_id == Snapshot.id)
        .where(TrendingEntry.topic_name == topic_name)
        .where(TrendingEntry.heat_score.isnot(None))
        .order_by(Snapshot.collected_at)
        .limit(200)
    )
    rows = result.all()
    if len(rows) < 2:
        raise HTTPException(status_code=422, detail="Not enough history to forecast")
    history = [(r.collected_at, r.heat_score) for r in rows]
    return await run_forecast(history, periods=periods)


@router.post("/anomalies/run")
async def run_anomaly_detection(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Snapshot).order_by(desc(Snapshot.collected_at)).limit(1)
    )
    snap = result.scalar_one_or_none()
    if snap is None:
        return {"updated": 0}

    result = await db.execute(
        select(TrendingEntry).where(TrendingEntry.snapshot_id == snap.id).order_by(TrendingEntry.rank)
    )
    entries = result.scalars().all()
    scores = [e.heat_score for e in entries]
    ranks = [e.rank for e in entries]
    anomalies = detect_anomalies(scores, ranks=ranks)

    for entry, anom in zip(entries, anomalies):
        entry.is_anomaly = anom.is_anomaly
        entry.anomaly_type = anom.anomaly_type
        entry.z_score = anom.z_score
        entry.rank_delta = anom.rank_delta
    await db.commit()
    return {"updated": len(entries)}
