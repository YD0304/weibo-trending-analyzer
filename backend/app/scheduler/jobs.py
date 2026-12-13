from __future__ import annotations
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import Snapshot, TrendingEntry
from app.scraper.weibo import fetch_trending

logger = logging.getLogger(__name__)


async def collect_snapshot(session: AsyncSession) -> None:
    items = await fetch_trending()
    if not items:
        logger.warning("fetch_trending returned empty list; skipping snapshot")
        return
    snap = Snapshot()
    session.add(snap)
    await session.flush()
    for item in items:
        entry = TrendingEntry(
            snapshot_id=snap.id,
            rank=item.rank,
            topic_name=item.topic_name,
            heat_score=item.heat_score,
            category=item.category,
            is_breaking=item.is_breaking,
        )
        session.add(entry)
    await session.commit()
    logger.info("Snapshot %d saved with %d entries", snap.id, len(items))
