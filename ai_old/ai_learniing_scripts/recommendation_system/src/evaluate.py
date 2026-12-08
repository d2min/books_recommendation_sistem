"""Evaluate held-out ratings and full-catalog top-K ranking."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from tqdm import tqdm

from src.data.split import validate_split
from src.metrics import ranking_metrics, regression_metrics
from src.models.ncf import NCF
from src.utils.logging import get_logger

logger = get_logger(__name__)


def mask_seen_scores(scores: torch.Tensor, book_ids: np.ndarray, seen_books: set[int]) -> torch.Tensor:
    if seen_books:
        mask = np.isin(book_ids, np.fromiter(seen_books, dtype=np.int64))
        if mask.any():
            scores[..., torch.as_tensor(mask, device=scores.device)] = -torch.inf
    return scores


def _predict_pairs(model: NCF, frame: pd.DataFrame, device: torch.device, batch_size: int = 8192) -> np.ndarray:
    model.eval()
    values = []
    with torch.no_grad():
        for start in range(0, len(frame), batch_size):
            part = frame.iloc[start:start + batch_size]
            users = torch.as_tensor(part.user_idx.to_numpy(copy=True), device=device, dtype=torch.long)
            books = torch.as_tensor(part.book_idx.to_numpy(copy=True), device=device, dtype=torch.long)
            values.append(model(users, books).clamp(1, 5).cpu().numpy())
    return np.concatenate(values)


def _topk_exact(model: NCF, users: list[int], candidates: np.ndarray, seen: dict[int, set[int]],
                k: int, device: torch.device, ranking: bool = False,
                user_chunk: int = 4, book_chunk: int = 8192) -> list[list[int]]:
    """Exact pair-model scores in bounded user-by-book tiles; no full score matrix."""
    all_recommendations: list[list[int]] = []
    model.eval()
    with torch.no_grad():
        user_table, book_table = model.get_embeddings()
        candidate_tensor = torch.as_tensor(candidates, device=device, dtype=torch.long)
        candidate_vectors = book_table.index_select(0, candidate_tensor)
        candidate_biases = model.book_bias(candidate_tensor).squeeze(-1)
        for offset in tqdm(range(0, len(users), user_chunk), desc=f"full-catalog top-{k}", leave=False):
            user_batch = users[offset:offset + user_chunk]
            user_tensor = torch.as_tensor(user_batch, device=device, dtype=torch.long)
            user_vectors = user_table.index_select(0, user_tensor)
            user_biases = model.user_bias(user_tensor).squeeze(-1)
            best_scores = torch.full((len(user_batch), k), -torch.inf, device=device)
            best_books = torch.full((len(user_batch), k), -1, dtype=torch.long, device=device)
            for start in range(0, len(candidates), book_chunk):
                books_np = candidates[start:start + book_chunk]
                n_books = len(books_np)
                user_grid = user_vectors[:, None, :].expand(-1, n_books, -1).reshape(-1, model.embedding_dim)
                book_grid = candidate_vectors[start:start + n_books][None, :, :].expand(
                    len(user_batch), -1, -1).reshape(-1, model.embedding_dim)
                user_bias_grid = user_biases[:, None].expand(-1, n_books).reshape(-1)
                book_bias_grid = candidate_biases[start:start + n_books][None, :].expand(
                    len(user_batch), -1).reshape(-1)
                scores = model.score_embedding_pairs(user_grid, book_grid, user_bias_grid,
                                                     book_bias_grid, ranking=ranking).reshape(len(user_batch), n_books)
                book_tensor = candidate_tensor[start:start + n_books]
                for row, user in enumerate(user_batch):
                    mask_seen_scores(scores[row], books_np, seen.get(user, set()))
                block_k = min(k, n_books)
                tile_scores, tile_pos = torch.topk(scores, block_k, dim=1)
                tile_books = book_tensor[tile_pos]
                merged_scores = torch.cat((best_scores, tile_scores), dim=1)
                merged_books = torch.cat((best_books, tile_books), dim=1)
                best_scores, positions = torch.topk(merged_scores, min(k, merged_scores.shape[1]), dim=1)
                best_books = torch.gather(merged_books, 1, positions)
            all_recommendations.extend(row[(row >= 0) & torch.isfinite(score)].cpu().tolist()
                                       for row, score in zip(best_books, best_scores))
    return all_recommendations


def evaluate(checkpoint_path: Path, split_dir: Path, artifacts_dir: Path, relevance_policy: str = "implicit",
             max_ranking_users: int = 20000, seed: int = 42) -> dict:
    if relevance_policy not in {"implicit", "rating_gte_4"}:
        raise ValueError("relevance_policy must be implicit or rating_gte_4")
    meta = validate_split(split_dir)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    cfg = checkpoint["config"]["model"]
    model = NCF(checkpoint["num_users"], checkpoint["num_books"], cfg["embedding_dim"],
                cfg["dropout"], cfg["name"]).to(device)
    model.load_state_dict(checkpoint["model"])
    test = pd.read_parquet(split_dir / "test.parquet")
    train = pd.read_parquet(split_dir / "train.parquet", columns=["user_idx", "book_idx", "rating"])
    val = pd.read_parquet(split_dir / "val.parquet", columns=["user_idx", "book_idx", "rating"])
    objective = checkpoint["config"]["training"].get("objective", "regression")
    predictions = _predict_pairs(model, test, device)
    rating_model = regression_metrics(test.rating.to_numpy(), predictions) if objective == "regression" else None
    train_mean = float(train.rating.mean())
    baseline = regression_metrics(test.rating.to_numpy(), np.full(len(test), train_mean))
    metrics: dict = {
        "regression": {"model": rating_model, "constant_train_mean_baseline": baseline,
                       "baseline_prediction": train_mean},
        "ranking": {"relevance_policy": relevance_policy,
                    "catalog": "all unique book_idx values in train; seen train + val items excluded",
                    "users_evaluated": 0, "users_total": int(test.user_idx.nunique()),
                    "sampled": False, "metrics": {}},
        "split_mode": meta["mode"],
    }
    users = sorted(test.user_idx.unique().tolist())
    if max_ranking_users > 0 and len(users) > max_ranking_users:
        users = sorted(np.random.default_rng(seed).choice(users, max_ranking_users, replace=False).tolist())
        metrics["ranking"]["sampled"] = True
    chosen_test = test[test.user_idx.isin(users)]
    target_by_user: dict[int, set[int]] = {}
    hidden: dict[int, set[int]] = {}
    participant_mask = set(users)
    for frame in (train, val):
        subset = frame[frame.user_idx.isin(participant_mask)]
        for user, book in subset[["user_idx", "book_idx"]].itertuples(index=False, name=None):
            hidden.setdefault(int(user), set()).add(int(book))
    for user, book, rating in chosen_test[["user_idx", "book_idx", "rating"]].itertuples(index=False, name=None):
        user = int(user)
        if relevance_policy == "implicit" or int(rating) >= 4:
            target_by_user.setdefault(user, set()).add(int(book))
        else:
            hidden.setdefault(user, set()).add(int(book))
    users = sorted(target_by_user)
    if not users:
        raise ValueError("No relevant test users under the selected relevance policy")
    candidates = np.sort(train.book_idx.unique().astype(np.int64))
    recommendations_at_max = _topk_exact(model, users, candidates, hidden, 20, device,
                                          ranking=objective == "ranking")
    metrics["ranking"]["model_score_source"] = ("independent sampled-negative logits" if objective == "ranking"
                                                  else "regression score")
    results = ranking_metrics(recommendations_at_max, [target_by_user[user] for user in users], [5, 10, 20])
    metrics["ranking"].update(users_evaluated=len(users), metrics=results)
    recommended_list = [book for row in recommendations_at_max for book in row]
    recommended_items = set(recommended_list)
    popularity = train.book_idx.value_counts()
    metrics["ranking"]["catalog_coverage_at_20"] = len(recommended_items) / max(len(candidates), 1)
    metrics["ranking"]["mean_recommended_book_popularity_at_20"] = (
        float(np.mean([int(popularity.get(book, 0)) for book in recommended_list])
              if recommended_list else 0.0))
    metrics["ranking"]["recall_equals_hit_rate_under_single_target_leave_one_out"] = meta["mode"] == "leave_one_out"
    metrics["ranking"]["precision_is_recall_divided_by_k_under_single_target_leave_one_out"] = meta["mode"] == "leave_one_out"
    metrics["ranking"]["candidate_books"] = len(candidates)
    metrics["ranking"]["seed_for_user_sample"] = seed
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    output_path = artifacts_dir / "eval_test.json"
    output_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    if rating_model is not None:
        logger.info("Test rating metrics: model RMSE=%.4f MAE=%.4f; constant baseline RMSE=%.4f MAE=%.4f",
                    rating_model["rmse"], rating_model["mae"], baseline["rmse"], baseline["mae"])
    else:
        logger.info("Ranking objective selected; rating RMSE is not meaningful. Constant baseline RMSE=%.4f MAE=%.4f",
                    baseline["rmse"], baseline["mae"])
    for k, values in results.items():
        logger.info("K=%s Recall=%.5f Precision=%.5f NDCG=%.5f MRR=%.5f HitRate=%.5f",
                    k, values["recall"], values["precision"], values["ndcg"], values["mrr"], values["hit_rate"])
    logger.info("Evaluation saved to %s", output_path)
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, default=Path("artifacts/split"))
    parser.add_argument("--artifacts-dir", type=Path, default=Path("artifacts/run_default"))
    parser.add_argument("--relevance-policy", choices=("implicit", "rating_gte_4"), default="implicit")
    parser.add_argument("--max-ranking-users", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    evaluate(args.model, args.data_dir, args.artifacts_dir, args.relevance_policy, args.max_ranking_users, args.seed)


if __name__ == "__main__":
    main()
