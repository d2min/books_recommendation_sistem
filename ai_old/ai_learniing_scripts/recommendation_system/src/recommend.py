"""Generate recommendations from a regression checkpoint."""
from __future__ import annotations

import argparse
import json
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from src.data.split import validate_split
from src.models.ncf import NCF
from src.utils.logging import get_logger

logger = get_logger(__name__)


def _user_history(ratings_path: Path, user_key: int) -> set[int]:
    import pyarrow.parquet as pq
    history: set[int] = set()
    parquet = pq.ParquetFile(ratings_path)
    for batch in parquet.iter_batches(columns=["user_key", "book_idx"], batch_size=500_000):
        frame = batch.to_pandas()
        selected = frame.loc[frame.user_key == user_key, "book_idx"]
        history.update(map(int, selected.tolist()))
    return history


def recommend(checkpoint_path: Path, user_keys: list[int], data_dir: Path, output_path: Path,
              split_dir: Path,
              top_k: int = 10, fallback_popular: bool = False, export_embeddings: Path | None = None) -> pd.DataFrame:
    if top_k <= 0:
        raise ValueError("top_k must be positive")
    validate_split(split_dir)
    with (data_dir / "user_mapping.pkl").open("rb") as stream:
        user_mapping = pickle.load(stream)
    with (data_dir / "book_mapping.pkl").open("rb") as stream:
        book_mapping = pickle.load(stream)
    inverse_books = {int(index): int(key) for key, index in book_mapping.items()}
    ratings_path, books_path = data_dir / "ratings_cleaned.parquet", data_dir / "books_cleaned.parquet"
    metadata = pd.read_parquet(books_path)
    metadata_by_key = metadata.set_index("book_key", drop=False) if "book_key" in metadata else None
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    cfg = checkpoint["config"]["model"]
    model = NCF(checkpoint["num_users"], checkpoint["num_books"], cfg["embedding_dim"], cfg["dropout"], cfg["name"])
    model.load_state_dict(checkpoint["model"])
    model.to(device).eval()
    objective = checkpoint["config"]["training"].get("objective", "regression")
    if export_embeddings:
        export_embeddings.mkdir(parents=True, exist_ok=True)
        users_emb, books_emb = model.get_embeddings()
        np.save(export_embeddings / "user_embeddings.npy", users_emb.detach().cpu().numpy())
        np.save(export_embeddings / "book_embeddings.npy", books_emb.detach().cpu().numpy())
        (export_embeddings / "user_mapping.json").write_text(json.dumps(user_mapping), encoding="utf-8")
        (export_embeddings / "book_mapping.json").write_text(json.dumps(book_mapping), encoding="utf-8")
    popularity = pd.read_parquet(split_dir / "train.parquet", columns=["book_idx"]).book_idx.value_counts()
    candidate_ids = np.sort(popularity.index.to_numpy(dtype=np.int64))
    count_by_book = popularity.to_dict()
    rows = []
    for user_key in user_keys:
        if user_key not in user_mapping:
            if not fallback_popular:
                raise ValueError(f"Unknown user_key={user_key}: cold start is not covered by this model")
            history: set[int] = set()
            user_idx = None
        else:
            user_idx = int(user_mapping[user_key])
            if not 0 <= user_idx < int(checkpoint["num_users"]):
                raise ValueError(f"user_key={user_key} maps to index {user_idx}, outside the trained user embeddings; cold start is not covered")
            history = _user_history(ratings_path, int(user_key))
        eligible = np.asarray([book for book in candidate_ids if int(book) not in history], dtype=np.int64)
        fallback = False
        if not eligible.size:
            if not fallback_popular:
                raise ValueError(f"User {user_key} has no available trained book candidates")
            fallback = True
            eligible = candidate_ids
        scored: list[tuple[int, float]] = []
        with torch.no_grad():
            if fallback or user_idx is None:
                scored = [(int(book), float(count_by_book[int(book)])) for book in eligible]
            else:
                book_indices = torch.as_tensor(eligible, device=device, dtype=torch.long)
                book_vectors = model.book_embedding.weight.index_select(0, book_indices)
                book_biases = model.book_bias(book_indices).squeeze(-1)
                user_tensor = torch.tensor([user_idx], device=device, dtype=torch.long)
                user_vector = model.user_embedding(user_tensor)
                user_bias = model.user_bias(user_tensor).squeeze(-1)
                for start in range(0, len(eligible), 8192):
                    end = min(start + 8192, len(eligible))
                    size = end - start
                    user_vectors = user_vector.expand(size, -1)
                    scores = model.score_embedding_pairs(
                        user_vectors, book_vectors[start:end], user_bias.expand(size),
                        book_biases[start:end], ranking=objective == "ranking")
                    if objective == "regression":
                        scores = scores.clamp(1, 5)
                    scored.extend((int(book), float(score)) for book, score in
                                  zip(eligible[start:end], scores.cpu().tolist()))
        top = sorted(scored, key=lambda pair: pair[1], reverse=True)[:top_k]
        for book_idx, score in top:
            book_key = inverse_books.get(book_idx)
            if book_key is None:
                raise ValueError(f"No original book_key maps to trained book_idx={book_idx}")
            record = {"user_key": user_key, "book_key": book_key, "book_idx": book_idx,
                      "predicted_score": score, "fallback": fallback}
            if metadata_by_key is not None and book_key in metadata_by_key.index:
                book_info = metadata_by_key.loc[book_key]
                if isinstance(book_info, pd.DataFrame):
                    book_info = book_info.iloc[0]
                for field in ("title", "author"):
                    if field in metadata.columns:
                        record[field] = book_info[field]
            rows.append(record)
    result = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.suffix.lower() == ".json":
        result.to_json(output_path, orient="records", force_ascii=False, indent=2)
    else:
        result.to_csv(output_path, index=False)
    logger.info("Saved %d recommendations to %s", len(result), output_path)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, default=Path("cleaned_data"))
    parser.add_argument("--split-dir", type=Path, default=Path("artifacts/split"))
    parser.add_argument("--user-key", type=int)
    parser.add_argument("--users-file", type=Path)
    parser.add_argument("--top-k", type=int, default=10)
    parser.add_argument("--output", type=Path, default=Path("recommendations.csv"))
    parser.add_argument("--fallback-popular", action="store_true")
    parser.add_argument("--export-embeddings", type=Path)
    args = parser.parse_args()
    if (args.user_key is None) == (args.users_file is None):
        parser.error("provide exactly one of --user-key or --users-file")
    if args.user_key is not None:
        keys = [args.user_key]
    else:
        frame = pd.read_parquet(args.users_file) if args.users_file.suffix.lower() == ".parquet" else pd.read_csv(args.users_file)
        if "user_key" not in frame:
            raise ValueError(f"--users-file requires user_key column; found {list(frame.columns)}")
        keys = frame.user_key.astype(int).tolist()
    recommend(args.model, keys, args.data_dir, args.output, args.split_dir, args.top_k,
              args.fallback_popular, args.export_embeddings)


if __name__ == "__main__":
    main()
