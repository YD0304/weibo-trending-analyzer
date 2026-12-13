import pytest
from app.ml.anomaly import detect_anomalies, AnomalyResult


def test_no_anomaly_stable_heat():
    scores = [1_000_000] * 20
    results = detect_anomalies(scores)
    assert all(not r.is_anomaly for r in results)


def test_heat_spike_detected():
    scores = [1_000_000] * 19 + [10_000_000]
    results = detect_anomalies(scores)
    last = results[-1]
    assert last.is_anomaly
    assert last.anomaly_type == "heat_spike"


def test_rank_jump_detected():
    ranks = list(range(50, 30, -1))  # rank 50 down to 31 (improving slowly)
    # inject a big jump: last rank = 10 (jumped from 31 → 10, delta = -21)
    ranks.append(10)
    scores = [1_000_000] * len(ranks)
    results = detect_anomalies(scores, ranks=ranks)
    last = results[-1]
    assert last.is_anomaly
    assert last.anomaly_type == "rank_jump"


def test_anomaly_result_fields():
    r = AnomalyResult(is_anomaly=True, anomaly_type="heat_spike", z_score=3.1, rank_delta=None)
    assert r.is_anomaly
    assert r.anomaly_type == "heat_spike"
