# Weibo Trending Analyzer

A full-stack platform that tracks **微博热搜 (Weibo Hot Search)** — scraping the public trending list every 15 minutes, persisting snapshots, and surfacing interactive analytics.

## Features

- **Live dashboard** — ranked trending topics with heat scores, anomaly badges, and auto-refresh
- **Topic lifecycle charts** — rank trajectory over time with anomaly markers
- **Anomaly detection** — z-score heat spikes (|z| > 2.5) and rank jumps (> 20 positions in one interval)
- **Prophet forecasting** — 4-hour heat score forecast with confidence bands
- **Explore page** — search and filter by topic name or category
- **No login required** — scrapes only public metadata from `s.weibo.com/top/summary`

## Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11 · FastAPI · APScheduler |
| DB | PostgreSQL 15 · SQLAlchemy 2 async · Alembic |
| ML | z-score anomaly · Prophet forecasting |
| Frontend | React 18 · TypeScript · Vite · TailwindCSS · Recharts |
| Infra | Docker Compose |

## Quick Start

```bash
cp .env.example .env        # review and edit if needed
docker compose up --build   # starts postgres + backend + frontend
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

The first scrape runs at startup and repeats every 15 minutes (configurable via `SCRAPE_INTERVAL_MINUTES`).

## Local Development

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Set DATABASE_URL to a local Postgres or SQLite URL in .env
uvicorn app.main:app --reload
```

Run tests:
```bash
pytest -v
```

### Frontend

```bash
cd frontend
npm install
npm run dev      # proxies /api → http://localhost:8000
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_DB` | `weibo_trending` | Database name |
| `POSTGRES_USER` | `postgres` | DB user |
| `POSTGRES_PASSWORD` | `postgres` | DB password |
| `DATABASE_URL` | see `.env.example` | Full async DSN |
| `SCRAPE_INTERVAL_MINUTES` | `15` | Scrape cadence |
| `CORS_ORIGINS` | `http://localhost:3000` | Allowed CORS origins |

## API Routes

```
GET  /health                                 Health check
GET  /api/trending/latest                    Latest snapshot entries (ranked)
GET  /api/trending/snapshots                 Recent snapshots (default: last 48)
GET  /api/trending/topics/{topic_name}       Topic rank/heat history
GET  /api/analytics/forecast/{topic_name}    Prophet forecast for a topic
POST /api/analytics/anomalies/run            Trigger anomaly detection on latest snapshot
```

## Project Layout

```
weibo-trending-analyzer/
├── backend/
│   ├── app/
│   │   ├── config.py          # pydantic-settings
│   │   ├── database.py        # async engine + get_db
│   │   ├── main.py            # FastAPI + lifespan scheduler
│   │   ├── models/db.py       # Snapshot, TrendingEntry ORM
│   │   ├── routers/           # trending.py, analytics.py
│   │   ├── schemas/           # Pydantic output schemas
│   │   ├── scraper/weibo.py   # BeautifulSoup scraper
│   │   ├── scheduler/jobs.py  # collect_snapshot()
│   │   └── ml/                # anomaly.py, forecast.py
│   ├── alembic/               # migrations
│   └── tests/                 # 17 pytest tests
├── frontend/
│   └── src/
│       ├── api.ts             # typed API client
│       ├── types.ts           # shared TypeScript types
│       ├── components/        # Layout, SparkLine, AnomalyBadge
│       └── pages/             # Dashboard, TopicDetail, Explore
├── docker-compose.yml
└── .env.example
```

## Phase 2 Roadmap

The DB schema has a clean hook point for post content:
- Add `posts` table with `entry_id` FK
- Add NLP pipeline (sentiment, keywords, propagation graph)
- Extend topic detail page with post feed and sentiment timeline

No changes to existing tables required.
