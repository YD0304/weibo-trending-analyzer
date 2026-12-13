from __future__ import annotations
import statistics
from dataclasses import dataclass

Z_THRESHOLD = 2.5
RANK_JUMP_THRESHOLD = 20


@dataclass
class AnomalyResult:
    is_anomaly: bool
    anomaly_type: str | None
    z_score: float | None
    rank_delta: int | None


def detect_anomalies(
    heat_scores: list[int | None],
    ranks: list[int] | None = None,
) -> list[AnomalyResult]:
    n = len(heat_scores)
    results: list[AnomalyResult] = []

    valid_scores = [s for s in heat_scores if s is not None]
    if len(valid_scores) < 2:
        return [AnomalyResult(False, None, None, None) for _ in heat_scores]

    mean = statistics.mean(valid_scores)
    stdev = statistics.stdev(valid_scores)

    for i, score in enumerate(heat_scores):
        z_score: float | None = None
        rank_delta: int | None = None
        anomaly_type: str | None = None

        if score is not None and stdev > 0:
            z_score = (score - mean) / stdev
            if abs(z_score) > Z_THRESHOLD:
                anomaly_type = "heat_spike"

        if ranks is not None and i > 0 and ranks[i] is not None and ranks[i - 1] is not None:
            rank_delta = ranks[i] - ranks[i - 1]
            if rank_delta < -RANK_JUMP_THRESHOLD:
                anomaly_type = "rank_jump"

        results.append(AnomalyResult(
            is_anomaly=anomaly_type is not None,
            anomaly_type=anomaly_type,
            z_score=round(z_score, 4) if z_score is not None else None,
            rank_delta=rank_delta,
        ))

    return results
