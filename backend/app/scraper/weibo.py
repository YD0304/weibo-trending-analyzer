from __future__ import annotations
import json
import re
import time
import urllib.parse
from dataclasses import dataclass

import httpx
from bs4 import BeautifulSoup

TRENDING_URL = "https://s.weibo.com/top/summary"
_GENVISITOR_URL = "https://passport.weibo.com/visitor/genvisitor2"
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


async def _acquire_visitor_cookies(client: httpx.AsyncClient) -> None:
    """
    Sina Visitor System: s.weibo.com serves a JavaScript cookie gate that
    normal HTTP clients hit. We replicate the genvisitor2 XHR to get
    SUB/SUBP visitor cookies so the trending page loads.
    """
    try:
        init_resp = await client.get(TRENDING_URL, follow_redirects=True)
        page = init_resp.text

        # Already past the gate if the page has trending table markup
        if "td-01" in page or ("td-02" in page and "tbody" in page):
            return

        # Extract request_id from the visitor page JavaScript
        request_id_m = re.search(r'request_id\s*=\s*["\']([^"\']{20,})["\']', page)
        if not request_id_m:
            return

        request_id = request_id_m.group(1)
        ver_m = re.search(r'["\s]ver["\s:=]+["\']?(\d{6,})["\']?', page)
        ver = ver_m.group(1) if ver_m else "20250916"
        rid = str(int(time.time() * 1000))

        body = urllib.parse.urlencode({
            "cb": "visitor_gray_callback",
            "ver": ver,
            "request_id": request_id,
            "tid": "",
            "from": "weibo",
            "webdriver": "false",
            "rid": rid,
            "return_url": TRENDING_URL,
        })
        gen_resp = await client.post(
            _GENVISITOR_URL,
            content=body,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Referer": str(init_resp.url),
                "Origin": "https://passport.weibo.com",
            },
        )

        # Response is JSONP: visitor_gray_callback({...})
        jsonp_m = re.search(
            r'visitor_gray_callback\s*\(\s*(\{.*?\})\s*\)',
            gen_resp.text,
            re.DOTALL,
        )
        if not jsonp_m:
            return
        data = json.loads(jsonp_m.group(1))
        if data.get("retcode") != 20000000:
            return

        cookie_data = data.get("data", {})
        sub = cookie_data.get("sub") or ""
        subp = cookie_data.get("subp") or ""
        if sub:
            client.cookies.set("SUB", sub, domain=".weibo.com")
        if subp:
            client.cookies.set("SUBP", subp, domain=".weibo.com")
    except Exception:
        pass  # Best-effort; scrape attempt continues


async def fetch_trending() -> list[TrendingItem]:
    async with httpx.AsyncClient(headers=HEADERS, follow_redirects=True, timeout=15) as client:
        await _acquire_visitor_cookies(client)
        resp = await client.get(TRENDING_URL)
        resp.raise_for_status()
    return _parse(resp.text)


def _parse(html: str) -> list[TrendingItem]:
    soup = BeautifulSoup(html, "html.parser")
    items: list[TrendingItem] = []
    for tr in soup.select("table tbody tr"):
        tds = tr.find_all("td")
        if len(tds) < 2:
            continue
        # td.td-01 holds the rank number; pinned/ad rows have an icon instead
        rank_text = tds[0].get_text(strip=True)
        try:
            rank = int(rank_text)
        except ValueError:
            continue
        # td.td-02: <a>topic name</a> + <span>heat score</span>
        link = tds[1].find("a")
        if not link:
            continue
        topic_name = normalize_topic_name(link.get_text(strip=True))
        # Heat score is in a plain <span> (direct child of td-02)
        direct_spans = tds[1].find_all("span", recursive=False)
        heat_span = direct_spans[0] if direct_spans else tds[1].find("span")
        heat_score = parse_heat_score(heat_span.get_text(strip=True) if heat_span else None)
        # td.td-03: <i class="icon-txt ...">category label</i>
        category: str | None = None
        is_breaking = False
        if len(tds) >= 3:
            icon = tds[2].find("i")
            if icon:
                category = icon.get_text(strip=True) or None
                cls = " ".join(icon.get("class") or [])
                is_breaking = "new" in cls or "breaking" in cls
        items.append(TrendingItem(
            rank=rank,
            topic_name=topic_name,
            heat_score=heat_score,
            category=category,
            is_breaking=is_breaking,
        ))
    return items
