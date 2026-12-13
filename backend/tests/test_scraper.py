import pytest
from app.scraper.weibo import normalize_topic_name, parse_heat_score, TrendingItem


def test_normalize_strips_hashes():
    assert normalize_topic_name("#话题A#") == "话题A"


def test_normalize_strips_whitespace():
    assert normalize_topic_name("  热搜  ") == "热搜"


def test_parse_heat_score_wan():
    assert parse_heat_score("1234万") == 12_340_000


def test_parse_heat_score_plain_int():
    assert parse_heat_score("5000") == 5000


def test_parse_heat_score_none():
    assert parse_heat_score(None) is None


def test_parse_heat_score_empty():
    assert parse_heat_score("") is None


def test_trending_item_dataclass():
    item = TrendingItem(rank=1, topic_name="话题A", heat_score=1_000_000, category="娱乐", is_breaking=False)
    assert item.rank == 1
    assert item.topic_name == "话题A"
