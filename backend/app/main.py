from __future__ import annotations
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import AsyncSessionLocal, engine
from app.models.db import Base
from app.scheduler.jobs import collect_snapshot

settings = get_settings()
scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async def _job():
        async with AsyncSessionLocal() as session:
            await collect_snapshot(session)

    scheduler.add_job(
        _job,
        "interval",
        minutes=settings.scrape_interval_minutes,
        id="collect_snapshot",
        next_run_time=datetime.now(timezone.utc),
    )
    scheduler.start()
    yield
    scheduler.shutdown(wait=False)
    await engine.dispose()


app = FastAPI(title="Weibo Trending Analyzer", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


from app.routers import trending as trending_router  # noqa: E402
from app.routers import analytics as analytics_router  # noqa: E402

app.include_router(trending_router.router)
app.include_router(analytics_router.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
