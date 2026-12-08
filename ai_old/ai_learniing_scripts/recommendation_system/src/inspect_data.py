"""Inspect the prepared ratings/books Parquet data and mapping files."""
from __future__ import annotations

import argparse
import ctypes
import json
import pickle
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from src.utils.logging import get_logger

logger = get_logger(__name__)
RATING_COLUMNS = {"rating_key", "user_key", "book_key", "rating", "user_idx", "book_idx"}


def _distribution(counts: pd.Series) -> dict[str, float | int]:
    return {
        "min": int(counts.min()), "median": float(counts.median()),
        "mean": float(counts.mean()), "max": int(counts.max()),
    }


def _available_ram_gb() -> float:
    class MemoryStatus(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    status = MemoryStatus()
    status.dwLength = ctypes.sizeof(status)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        raise OSError("Unable to query available system RAM")
    return status.ullAvailPhys / (1024 ** 3)


def inspect_data(data_dir: Path, artifacts_dir: Path) -> dict[str, Any]:
    ratings_path = data_dir / "ratings_cleaned.parquet"
    books_path = data_dir / "books_cleaned.parquet"
    for path in (ratings_path, books_path, data_dir / "user_mapping.pkl", data_dir / "book_mapping.pkl"):
        if not path.is_file():
            raise FileNotFoundError(f"Required input file is missing: {path}")
    rfile, bfile = pq.ParquetFile(ratings_path), pq.ParquetFile(books_path)
    ratings_schema, books_schema = str(rfile.schema_arrow), str(bfile.schema_arrow)
    logger.info("Ratings schema:\n%s", ratings_schema)
    logger.info("Books schema:\n%s", books_schema)
    logger.info("Ratings first rows:\n%s", next(rfile.iter_batches(batch_size=5)).to_pandas().to_string(index=False))
    logger.info("Books first rows:\n%s", next(bfile.iter_batches(batch_size=5)).to_pandas().to_string(index=False))
    rating_columns = set(rfile.schema.names)
    missing = sorted(RATING_COLUMNS - rating_columns)
    if missing:
        raise ValueError(f"Ratings parquet lacks critical columns {missing}; found {sorted(rating_columns)}")
    ratings = pd.read_parquet(ratings_path, columns=sorted(RATING_COLUMNS))
    books = pd.read_parquet(books_path)
    with (data_dir / "user_mapping.pkl").open("rb") as stream:
        user_mapping = pickle.load(stream)
    with (data_dir / "book_mapping.pkl").open("rb") as stream:
        book_mapping = pickle.load(stream)
    nan_counts = {key: int(value) for key, value in ratings.isna().sum().items()}
    if any(nan_counts.values()):
        raise ValueError(f"Missing values in critical ratings columns: {nan_counts}")
    if not ratings["rating"].between(1, 5).all():
        raise ValueError("rating values must all be integers in the range 1..5")
    idx_validation: dict[str, Any] = {}
    for column in ("user_idx", "book_idx"):
        values = ratings[column]
        unique = int(values.nunique())
        idx_validation[column] = {
            "min": int(values.min()), "max": int(values.max()), "nunique": unique,
            "dense_zero_based": bool(values.min() == 0 and values.max() + 1 == unique),
            "has_negative_one": bool((values == -1).any()),
        }
    user_agreement = all(int(user_mapping.get(int(k), -2)) == int(i)
                         for k, i in ratings[["user_key", "user_idx"]].drop_duplicates().itertuples(index=False, name=None))
    book_agreement = all(int(book_mapping.get(int(k), -2)) == int(i)
                         for k, i in ratings[["book_key", "book_idx"]].drop_duplicates().itertuples(index=False, name=None))
    user_agreement = (user_agreement and len(user_mapping) == ratings["user_idx"].nunique()
                      and len(set(user_mapping.values())) == len(user_mapping))
    book_agreement = (book_agreement and len(book_mapping) == ratings["book_idx"].nunique()
                      and len(set(book_mapping.values())) == len(book_mapping))
    # Compare file order and rating_key order, and assess per-user monotonicity.
    keys = ratings
    file_order_monotonic = bool(keys["rating_key"].is_monotonic_increasing)
    key_unique = bool(keys["rating_key"].is_unique)
    per_user_monotonic = bool(keys.groupby("user_idx", sort=False)["rating_key"].apply(
        lambda x: x.is_monotonic_increasing).all())
    duplicate_pairs = int(ratings.duplicated(["user_idx", "book_idx"]).sum())
    duplicate_source_pairs = int(ratings.duplicated(["user_key", "book_key"]).sum())
    if duplicate_pairs or duplicate_source_pairs:
        raise ValueError(f"Duplicate user-book interactions found: indexed={duplicate_pairs}, source_keys={duplicate_source_pairs}")
    if not user_agreement or not book_agreement:
        raise ValueError("Mapping files do not agree with user_idx/book_idx values in ratings parquet")
    invalid_dense = [column for column, values in idx_validation.items() if not values["dense_zero_based"] or values["has_negative_one"]]
    if invalid_dense:
        raise ValueError(f"Index columns are not dense zero-based indices: {invalid_dense}")
    user_counts = ratings.groupby("user_idx").size()
    book_counts = ratings.groupby("book_idx").size()
    rating_counts = {str(int(k)): int(v) for k, v in ratings["rating"].value_counts().sort_index().items()}
    chronological = file_order_monotonic and key_unique and per_user_monotonic
    rating_key_min, rating_key_max = int(keys.rating_key.min()), int(keys.rating_key.max())
    key_gaps = max(0, rating_key_max - rating_key_min + 1 - keys["rating_key"].nunique())
    verdict = ("rating_key можно считать порядком времени" if chronological
               else "нельзя, сплит будет детерминированным произвольным, а не хронологическим")
    report = {
        "ratings_rows": int(len(ratings)), "books_rows": int(len(books)),
        "available_ram_gb_at_inspection": round(_available_ram_gb(), 3),
        "ratings_schema": ratings_schema, "books_schema": books_schema,
        "ratings_dtypes": {k: str(v) for k, v in ratings.dtypes.items()},
        "books_dtypes": {k: str(v) for k, v in books.dtypes.items()},
        "books_columns": list(books.columns), "missing_values": nan_counts,
        "rating_range": [int(ratings["rating"].min()), int(ratings["rating"].max())],
        "ratings_distribution": rating_counts,
        "dense_indices": idx_validation,
        "mapping_sizes": {"users": len(user_mapping), "books": len(book_mapping)},
        "mapping_consistency": {"user_mapping_matches": user_agreement, "book_mapping_matches": book_agreement},
        "pair_uniqueness": {"user_idx_book_idx_duplicates": duplicate_pairs,
                            "user_key_book_key_duplicates": duplicate_source_pairs},
        "rating_key_chronology": {
            "file_order_monotonic": file_order_monotonic, "unique": key_unique,
            "monotonic_within_user_in_file_order": per_user_monotonic,
            "min": rating_key_min, "max": rating_key_max, "repeated_keys": int(len(keys) - keys.rating_key.nunique()),
            "missing_integer_keys_in_range": int(key_gaps),
            "verdict": verdict,
        },
        "interactions_per_user": _distribution(user_counts),
        "interactions_per_book": _distribution(book_counts),
        "matrix_density": float(len(ratings) / (ratings["user_idx"].nunique() * ratings["book_idx"].nunique())),
        "catalog_book_keys_unique": bool(books["book_key"].is_unique) if "book_key" in books else False,
    }
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    (artifacts_dir / "data_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# Data inspection report", "", f"- Ratings rows: {report['ratings_rows']:,}",
        f"- Books rows: {report['books_rows']:,}", f"- Rating range: {report['rating_range']}",
        f"- Available RAM at inspection: {report['available_ram_gb_at_inspection']:.2f} GiB",
        f"- User interactions: {report['interactions_per_user']}",
        f"- Book interactions: {report['interactions_per_book']}",
        f"- Dense indices: `{json.dumps(idx_validation, ensure_ascii=False)}`",
        f"- Mapping consistency: `{report['mapping_consistency']}`",
        f"- Duplicate (user_idx, book_idx) pairs: {duplicate_pairs}",
        f"- Rating-key chronology verdict: **{verdict}**",
        f"- Rating-key checks: `{report['rating_key_chronology']}`", "",
        "## Schemas",         "```", ratings_schema, books_schema, "```", "",
    ]
    (artifacts_dir / "data_report.md").write_text("\n".join(lines), encoding="utf-8")
    logger.info("Chronology verdict: %s",
                "rating_key can be considered chronological" if chronological
                else "cannot be assumed chronological; split is deterministic, not chronological")
    logger.info("Reports saved under %s", artifacts_dir)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("cleaned_data"))
    parser.add_argument("--artifacts-dir", type=Path, default=Path("artifacts"))
    args = parser.parse_args()
    inspect_data(args.data_dir, args.artifacts_dir)


if __name__ == "__main__":
    main()
