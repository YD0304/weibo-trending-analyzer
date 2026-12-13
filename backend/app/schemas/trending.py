from __future__ import annotations
from datetime import datetime
from pydantic import BaseModel


class TrendingEntryOut(BaseModel):
    id: int
    snapshot_id: int
    rank: int
    topic_name: str
    heat_score: int | None
    category: str | None
    is_breaking: bool
    is_anomaly: bool
    anomaly_type: str | None
    z_score: float | None
    rank_delta: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


class SnapshotOut(BaseModel):
    id: int
    collected_at: datetime
    entries: list[TrendingEntryOut] = []

    model_config = {"from_attributes": True}


class TopicHistoryPoint(BaseModel):
    collected_at: datetime
    rank: int
    heat_score: int | None
    is_anomaly: bool
    anomaly_type: str | None
