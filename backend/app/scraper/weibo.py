from __future__ import annotations
import re
from dataclasses import dataclass

import httpx
from bs4 import BeautifulSoup


TRENDING_URL = "https://s.weibo.com/top/summary"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Referer": "https://weibo.com/",
}


@dataclass
class TrendingItem:
    rank: int
    topic_name: str
    heat_score: int | None
    category: str | None
    is_breaking: bool


def normalize_topic_name(raw: str) -> str:
    return raw.strip().strip("#")


def parse_heat_score(raw: str | None) -> int | None:
    if not raw:
        return None
    raw = raw.strip()
    if not raw:
        return None
    match = re.match(r"^([\d.]+)(万)?$", raw)
    if not match:
        return None
    value = float(match.group(1))
    if match.group(2) == "万":
        value *= 10_000
    return int(value)


async def fetch_trending() -> list[TrendingItem]:
    async with httpx.AsyncClient(headers=HEADERS, follow_redirects=True, timeout=15) as client:
        resp = await client.get(TRENDING_URL)
        resp.raise_for_status()
    return _parse(resp.text)


def _parse(html: str) -> list[TrendingItem]:
    soup = BeautifulSoup(html, "html.parser")
    items: list[TrendingItem] = []
    for tr in soup.select("table.m-table tbody tr"):
        tds = tr.find_all("td")
        if len(tds) < 2:
            continue
        rank_text = tds[0].get_text(strip=True)
        try:
            rank = int(rank_text)
        except ValueError:
            continue
        link = tds[1].find("a")
        if not link:
            continue
        topic_name = normalize_topic_name(link.get_text(strip=True))
        hot_span = tds[1].find("span", class_=re.compile(r"hot"))
        heat_score = parse_heat_score(hot_span.get_text(strip=True) if hot_span else None)
        category_span = tds[1].find("span", class_=re.compile(r"label"))
        category = category_span.get_text(strip=True) if category_span else None
        is_breaking = bool(tds[1].find("span", class_=re.compile(r"new|breaking|breaknews")))
        items.append(TrendingItem(
            rank=rank,
            topic_name=topic_name,
            heat_score=heat_score,
            category=category,
            is_breaking=is_breaking,
        ))
    return items
