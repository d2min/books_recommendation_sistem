"""Regression and top-K ranking metrics."""
from __future__ import annotations

import numpy as np


def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    truth, pred = np.asarray(y_true, dtype=np.float64), np.asarray(y_pred, dtype=np.float64)
    if truth.shape != pred.shape or truth.size == 0:
        raise ValueError("Regression arrays must have equal, non-zero shape")
    error = pred - truth
    return {"rmse": float(np.sqrt(np.mean(error ** 2))), "mae": float(np.mean(np.abs(error)))}


def ranking_metrics(recommended: list[list[int]], relevant: list[set[int]], k_values: list[int]) -> dict[str, dict[str, float]]:
    if len(recommended) != len(relevant) or not recommended:
        raise ValueError("Recommendations and relevance sets must be non-empty and have equal length")
    result: dict[str, dict[str, float]] = {}
    for k in k_values:
        if k <= 0:
            raise ValueError("K must be positive")
        recall, precision, ndcg, mrr, hit = [], [], [], [], []
        for recs, targets in zip(recommended, relevant):
            top = recs[:k]
            hits = [1 if item in targets else 0 for item in top]
            count = sum(hits)
            recall.append(count / len(targets) if targets else 0.0)
            precision.append(count / k)
            dcg = sum(value / np.log2(position + 2) for position, value in enumerate(hits))
            ideal_count = min(len(targets), k)
            idcg = sum(1.0 / np.log2(position + 2) for position in range(ideal_count))
            ndcg.append(dcg / idcg if idcg else 0.0)
            positions = [i for i, value in enumerate(hits, start=1) if value]
            mrr.append(1.0 / positions[0] if positions else 0.0)
            hit.append(float(count > 0))
        result[str(k)] = {
            "recall": float(np.mean(recall)), "precision": float(np.mean(precision)),
            "ndcg": float(np.mean(ndcg)), "mrr": float(np.mean(mrr)),
            "hit_rate": float(np.mean(hit)),
        }
    return result
