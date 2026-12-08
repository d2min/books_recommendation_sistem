"""Deterministic leakage-aware dataset splitting."""
from __future__ import annotations

import argparse
import hashlib
import json
import warnings
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd

from src.utils.logging import get_logger
from src.utils.seed import set_seed

logger = get_logger(__name__)
MODES = ("leave_one_out", "global_time_split", "random_split")
REQUIRED = {"rating_key", "user_idx", "book_idx", "rating"}


def split_frame(frame: pd.DataFrame, mode: Literal["leave_one_out", "global_time_split", "random_split"] = "leave_one_out",
                seed: int = 42) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    missing = sorted(REQUIRED - set(frame.columns))
    if missing:
        raise ValueError(f"Missing required split columns {missing}; found {sorted(frame.columns)}")
    data = frame
    if data[["user_idx", "book_idx", "rating_key", "rating"]].isna().any().any():
        raise ValueError("Split input contains NaN in a required column")
    if data.duplicated(["user_idx", "book_idx"]).any():
        raise ValueError("Input contains duplicate (user_idx, book_idx) interactions; inspect/fix upstream data")
    if mode == "leave_one_out":
        ordered = data.sort_values(["user_idx", "rating_key", "book_idx"], kind="mergesort")
        group_pos = ordered.groupby("user_idx", sort=False).cumcount()
        group_size = ordered.groupby("user_idx", sort=False)["user_idx"].transform("size")
        test = ordered[group_pos == group_size - 1]
        val = ordered[(group_pos == group_size - 2) & (group_size >= 2)]
        train = ordered[group_pos < group_size - 2]
        order_rule = "within user: rating_key ascending, then book_idx ascending; rating_key is treated as deterministic order, not asserted chronology"
        if val.empty:
            raise ValueError("Validation split is empty; leave_one_out requires at least two interactions for some users")
    elif mode == "global_time_split":
        ordered = data.sort_values(["rating_key", "book_idx"], kind="mergesort")
        n = len(ordered)
        train, val, test = ordered.iloc[:int(n * .8)], ordered.iloc[int(n * .8):int(n * .9)], ordered.iloc[int(n * .9):]
        order_rule = "global rating_key ascending, book_idx tie-break; chronology must be independently established"
    elif mode == "random_split":
        warnings.warn("random_split has temporal leakage risk and is not a chronological evaluation.", RuntimeWarning)
        ordered = data.sample(frac=1, random_state=seed)
        n = len(ordered)
        train, val, test = ordered.iloc[:int(n * .8)], ordered.iloc[int(n * .8):int(n * .9)], ordered.iloc[int(n * .9):]
        order_rule = "deterministic random permutation; explicit leakage warning"
    else:
        raise ValueError(f"Unsupported mode {mode}; choose one of {MODES}")
    outputs = [part.reset_index(drop=True) for part in (train, val, test)]
    if outputs[1].empty or outputs[2].empty:
        raise ValueError("Validation and test splits must both be non-empty")
    return (*outputs, {"mode": mode, "seed": seed, "order_rule": order_rule})


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_split(input_path: Path, output_dir: Path, mode: str, seed: int, report_path: Path | None = None) -> dict:
    input_path = input_path.resolve()
    source_stat = input_path.stat()
    source_fingerprint = {"size_bytes": source_stat.st_size, "mtime_ns": source_stat.st_mtime_ns}
    output_dir.mkdir(parents=True, exist_ok=True)
    meta_path = output_dir / "meta.json"
    if meta_path.exists():
        old = json.loads(meta_path.read_text(encoding="utf-8"))
        if (old.get("mode"), old.get("seed"), old.get("source"), old.get("source_fingerprint")) != (
                mode, seed, str(input_path), source_fingerprint):
            raise ValueError("Existing split metadata belongs to a different source/mode/seed; use a new output directory")
        validate_split(output_dir)
        if report_path and report_path.exists():
            report = json.loads(report_path.read_text(encoding="utf-8"))
            verdict = report["rating_key_chronology"]["verdict"]
            old["rating_key_chronology_verdict"] = verdict
            old["order_rule"] = (
                f"within user: rating_key ascending, book_idx ascending tie-break; "
                f"inspection verdict: {verdict}"
            )
            meta_path.write_text(json.dumps(old, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info("Verified and reused existing split at %s", output_dir)
        return old
    frame = pd.read_parquet(input_path, columns=["rating_key", "user_idx", "book_idx", "rating"])
    train, val, test, details = split_frame(frame, mode, seed)
    num_users, num_books = int(frame["user_idx"].max()) + 1, int(frame["book_idx"].max()) + 1
    total_users, total_books = int(frame["user_idx"].nunique()), int(frame["book_idx"].nunique())
    unseen_books = int(np.setdiff1d(frame["book_idx"].unique(), train["book_idx"].unique()).size)
    unseen_users = int(np.setdiff1d(frame["user_idx"].unique(), train["user_idx"].unique()).size)
    del frame
    sizes = {"train": len(train), "val": len(val), "test": len(test)}
    meta = {
        "schema_version": 1, **details, "source": str(input_path), "source_fingerprint": source_fingerprint,
        "num_users": num_users, "num_books": num_books,
        "total_unique_users": total_users, "total_unique_books": total_books,
        "unseen_books": unseen_books, "unseen_users": unseen_users,
        "candidate_definition": "unique book_idx values present in train.parquet",
        "ranking_seen_exclusion": "train items for validation; train + validation items for test",
    }
    if report_path and report_path.exists():
        try:
            report = json.loads(report_path.read_text(encoding="utf-8"))
            chronology_verdict = report["rating_key_chronology"]["verdict"]
            meta["rating_key_chronology_verdict"] = chronology_verdict
            meta["order_rule"] = (
                f"within user: rating_key ascending, book_idx ascending tie-break; "
                f"inspection verdict: {chronology_verdict}"
            )
        except (KeyError, json.JSONDecodeError) as exc:
            raise ValueError(f"Invalid inspection report {report_path}: {exc}") from exc
    paths = {}
    parts = dict(zip(("train", "val", "test"), (train, val, test)))
    del train, val, test
    for name in ("train", "val", "test"):
        part = parts.pop(name)
        path = output_dir / f"{name}.parquet"
        part.to_parquet(path, index=False)
        paths[name] = {"rows": len(part), "sha256": _sha256(path), "path": path.name}
        del part
    meta["splits"] = paths
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info("Split sizes: train=%d val=%d test=%d; unseen books=%d users=%d",
                sizes["train"], sizes["val"], sizes["test"], meta["unseen_books"], meta["unseen_users"])
    return meta


def validate_split(split_dir: Path) -> dict:
    meta_path = split_dir / "meta.json"
    if not meta_path.is_file():
        raise FileNotFoundError(f"Split metadata is required: {meta_path}")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    for name in ("train", "val", "test"):
        entry = meta.get("splits", {}).get(name)
        if not entry:
            raise ValueError(f"Split metadata lacks {name} information")
        path = split_dir / entry["path"]
        if not path.is_file() or _sha256(path) != entry["sha256"]:
            raise ValueError(f"{name} split is missing or its checksum differs from meta.json")
    return meta


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("cleaned_data/ratings_cleaned.parquet"))
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/split"))
    parser.add_argument("--mode", choices=MODES, default="leave_one_out")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--report", type=Path, default=Path("artifacts/data_report.json"))
    args = parser.parse_args()
    set_seed(args.seed)
    run_split(args.input, args.output_dir, args.mode, args.seed, args.report if args.report.exists() else None)


if __name__ == "__main__":
    main()
