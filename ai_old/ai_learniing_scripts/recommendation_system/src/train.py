"""Train NCF regression model with validation, AMP, and resumable checkpoints."""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import platform
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import torch
from torch import nn
from tqdm import tqdm

from src.data.dataset import InteractionDataset, make_loader
from src.data.negative_sampling import NegativeSampler
from src.data.split import validate_split
from src.models.ncf import NCF
from src.utils.config import load_config
from src.utils.logging import get_logger
from src.utils.seed import set_seed

logger = get_logger(__name__)


def _validate(model: NCF, loader: torch.utils.data.DataLoader, device: torch.device) -> float:
    model.eval()
    total_squared, count = 0.0, 0
    with torch.no_grad():
        for users, books, ratings in loader:
            users, books, ratings = users.to(device), books.to(device), ratings.to(device)
            predictions = model(users, books)
            total_squared += torch.sum((predictions - ratings) ** 2).item()
            count += len(ratings)
    if not count:
        raise ValueError("Validation dataset is empty")
    return float(np.sqrt(total_squared / count))


def _validate_ranking(model: NCF, loader: torch.utils.data.DataLoader, sampler: NegativeSampler,
                      device: torch.device, negatives_per_positive: int) -> float:
    model.eval()
    total_loss, total_count = 0.0, 0
    criterion = nn.BCEWithLogitsLoss(reduction="sum")
    with torch.no_grad():
        for users, books, ratings in loader:
            positive = ratings >= 4
            users, books = users[positive], books[positive]
            if not len(users):
                continue
            negatives = sampler.sample(users.numpy(), negatives_per_positive)
            all_users = torch.cat((users, users.repeat_interleave(negatives_per_positive))).to(device)
            all_books = torch.cat((books, torch.as_tensor(negatives.reshape(-1), dtype=torch.long))).to(device)
            targets = torch.cat((torch.ones(len(users)), torch.zeros(len(users) * negatives_per_positive))).to(device)
            loss = criterion(model.forward_logits(all_users, all_books), targets)
            total_loss += float(loss.item())
            total_count += len(targets)
    if not total_count:
        raise ValueError("Validation has no positive ratings (rating >= 4) for ranking objective")
    return total_loss / total_count


def train(config_path: Path, split_dir: Path, artifacts_dir: Path, resume: Path | None = None,
          smoke: bool = False) -> Path:
    config = load_config(config_path)
    meta = validate_split(split_dir)
    seed = int(config.get("seed", 42))
    set_seed(seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type == "cpu":
        logger.warning("CUDA is unavailable; CPU training will be substantially slower")
    train_set = InteractionDataset.from_parquet(
        split_dir / config["data"]["train_file"],
        int(config["data"]["smoke_rows"]) if smoke else None)
    val_set = InteractionDataset.from_parquet(split_dir / config["data"]["val_file"])
    batch_size = int(config["training"]["batch_size"])
    train_loader = make_loader(train_set, batch_size, int(config["training"]["num_workers"]), shuffle=True,
                               pin_memory=device.type == "cuda")
    val_loader = make_loader(val_set, batch_size, int(config["training"]["num_workers"]), pin_memory=device.type == "cuda")
    if smoke:
        config["training"]["epochs"] = min(int(config["training"]["epochs"]), 2)
    sample_mean = float(train_set.ratings.mean())
    model_cfg, train_cfg = config["model"], config["training"]
    objective = train_cfg.get("objective", "regression")
    if objective not in {"regression", "ranking"}:
        raise ValueError("training.objective must be 'regression' or 'ranking'")
    model = NCF(meta["num_users"], meta["num_books"], int(model_cfg["embedding_dim"]),
                float(model_cfg["dropout"]), str(model_cfg["name"]), sample_mean).to(device)
    logger.info("Parameters: %s", model.parameter_breakdown())
    embedding_params = [model.user_embedding.weight, model.book_embedding.weight]
    embedding_ids = {id(parameter) for parameter in embedding_params}
    other_params = [parameter for parameter in model.parameters() if id(parameter) not in embedding_ids]
    optimizer = torch.optim.AdamW([
        {"params": embedding_params, "lr": float(train_cfg.get("embedding_learning_rate", train_cfg["learning_rate"])),
         "weight_decay": 0.0},
        {"params": other_params, "lr": float(train_cfg["learning_rate"]),
         "weight_decay": float(train_cfg["weight_decay"])},
    ])
    scheduler_name = train_cfg["scheduler"]
    if scheduler_name == "plateau":
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="min", patience=1)
    elif scheduler_name == "cosine":
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=int(train_cfg["epochs"]))
    else:
        raise ValueError("training.scheduler must be 'plateau' or 'cosine'")
    scaler = torch.amp.GradScaler("cuda", enabled=device.type == "cuda" and bool(train_cfg["amp"]))
    if train_cfg["loss"] not in {"mse", "huber"}:
        raise ValueError("training.loss must be 'mse' or 'huber'")
    criterion = nn.MSELoss() if train_cfg["loss"] == "mse" else nn.SmoothL1Loss()
    negatives_per_positive = int(train_cfg.get("negatives_per_positive", 4))
    sampler = None
    if objective == "ranking":
        train_pairs_frame = pd.read_parquet(split_dir / config["data"]["train_file"],
                                            columns=["user_idx", "book_idx"])
        heldout_frames = [pd.read_parquet(split_dir / config["data"][f"{name}_file"],
                                          columns=["user_idx", "book_idx"])
                          for name in ("val", "test")]
        heldout_pairs = itertools.chain.from_iterable(
            frame.itertuples(index=False, name=None) for frame in heldout_frames)
        popularity = np.bincount(train_pairs_frame.book_idx.to_numpy(dtype=np.int64),
                                 minlength=meta["num_books"])
        sampler = NegativeSampler(meta["num_books"],
                                  train_pairs_frame.itertuples(index=False, name=None), heldout_pairs,
                                  popularity=popularity,
                                  popularity_weight=float(train_cfg.get("popularity_weight", 0.0)), seed=seed)
        del train_pairs_frame, heldout_frames
    start_epoch, best_metric, no_improve = 0, float("inf"), 0
    if resume:
        checkpoint = torch.load(resume, map_location=device, weights_only=False)
        if checkpoint.get("split_meta") != meta:
            raise ValueError("Checkpoint was trained with different split metadata; resume requires the exact same split")
        model.load_state_dict(checkpoint["model"])
        optimizer.load_state_dict(checkpoint["optimizer"])
        scheduler.load_state_dict(checkpoint["scheduler"])
        scaler.load_state_dict(checkpoint["scaler"])
        start_epoch, best_metric = int(checkpoint["epoch"]) + 1, float(checkpoint["best_metric"])
        no_improve = int(checkpoint.get("no_improve", 0))
        logger.info("Resumed checkpoint %s at epoch %d", resume, start_epoch)
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    history_path = artifacts_dir / "history.jsonl"
    metrics_path = artifacts_dir / "metrics.csv"
    if start_epoch == 0:
        history_path.write_text("", encoding="utf-8")
        with metrics_path.open("w", newline="", encoding="utf-8") as stream:
            csv.writer(stream).writerow(["epoch", "train_loss", "val_metric", "epoch_seconds"])
    max_steps = int(train_cfg["log_every_steps"])
    accumulation = int(train_cfg["gradient_accumulation_steps"])
    for epoch in range(start_epoch, int(train_cfg["epochs"])):
        model.train()
        start_time, sample_count, running_loss = time.perf_counter(), 0, 0.0
        optimizer.zero_grad(set_to_none=True)
        progress = tqdm(enumerate(train_loader, start=1), total=len(train_loader), desc=f"epoch {epoch + 1}")
        for step, (users, books, ratings) in progress:
            users, books, ratings = users.to(device, non_blocking=True), books.to(device, non_blocking=True), ratings.to(device, non_blocking=True)
            with torch.autocast(device_type=device.type, enabled=device.type == "cuda" and bool(train_cfg["amp"])):
                if objective == "ranking":
                    positive = ratings >= 4
                    users, books = users[positive], books[positive]
                    if not len(users):
                        continue
                    assert sampler is not None
                    negatives = sampler.sample(users.detach().cpu().numpy(), negatives_per_positive)
                    all_users = torch.cat((users, users.repeat_interleave(negatives_per_positive)))
                    all_books = torch.cat((books, torch.as_tensor(negatives.reshape(-1), dtype=torch.long,
                                                                   device=books.device)))
                    labels = torch.cat((torch.ones(len(users)), torch.zeros(len(users) * negatives_per_positive)))
                    loss = nn.functional.binary_cross_entropy_with_logits(
                        model.forward_logits(all_users, all_books), labels.to(device)) / accumulation
                else:
                    loss = criterion(model(users, books), ratings) / accumulation
            scaler.scale(loss).backward()
            if step % accumulation == 0 or step == len(train_loader):
                scaler.unscale_(optimizer)
                nn.utils.clip_grad_norm_(model.parameters(), float(train_cfg["max_grad_norm"]))
                scaler.step(optimizer)
                scaler.update()
                optimizer.zero_grad(set_to_none=True)
            batch_loss = float(loss.detach().item()) * accumulation
            running_loss += batch_loss * len(ratings)
            sample_count += len(ratings)
            if step % max_steps == 0 or step == len(train_loader):
                elapsed = time.perf_counter() - start_time
                speed = sample_count / max(elapsed, 1e-9)
                remaining = (len(train_loader) - step) * elapsed / max(step, 1)
                peak = torch.cuda.max_memory_allocated(device) / (1024 ** 3) if device.type == "cuda" else 0.0
                logger.info("epoch=%d step=%d loss=%.5f samples/sec=%.1f ETA=%.1fs peak_vram_gb=%.3f",
                            epoch + 1, step, running_loss / sample_count, speed, remaining, peak)
        train_loss = running_loss / max(sample_count, 1)
        val_metric = (_validate(model, val_loader, device) if objective == "regression"
                      else _validate_ranking(model, val_loader, sampler, device, negatives_per_positive))
        if scheduler_name == "plateau":
            scheduler.step(val_metric)
        else:
            scheduler.step()
        elapsed = time.perf_counter() - start_time
        record = {"epoch": epoch + 1, "train_loss": train_loss, "val_metric": val_metric,
                  "epoch_seconds": elapsed, "samples_per_second": sample_count / max(elapsed, 1e-9)}
        with history_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record) + "\n")
        with metrics_path.open("a", newline="", encoding="utf-8") as stream:
            csv.writer(stream).writerow([record["epoch"], train_loss, val_metric, elapsed])
        improved = val_metric < best_metric
        if improved:
            best_metric, no_improve = val_metric, 0
        else:
            no_improve += 1
        checkpoint_data = {
            "model": model.state_dict(), "optimizer": optimizer.state_dict(), "scheduler": scheduler.state_dict(),
            "scaler": scaler.state_dict(), "epoch": epoch, "best_metric": best_metric,
            "no_improve": no_improve,
            "config": config, "num_users": meta["num_users"], "num_books": meta["num_books"],
            "split_meta_version": meta["schema_version"], "split_meta": meta, "seed": seed,
        }
        torch.save(checkpoint_data, artifacts_dir / "last.pt")
        if improved:
            torch.save(checkpoint_data, artifacts_dir / "best.pt")
        logger.info("epoch=%d objective=%s train_loss=%.5f val_metric=%.5f seconds=%.1f",
                    epoch + 1, objective, train_loss, val_metric, elapsed)
        if no_improve >= int(train_cfg["patience"]):
            logger.info("Early stopping after %d epochs without validation improvement", no_improve)
            break
    manifest: dict[str, Any] = {
        "config": config, "seed": seed, "python_version": platform.python_version(),
        "torch_version": torch.__version__, "numpy_version": np.__version__,
        "pandas_version": pd.__version__, "pyarrow_version": __import__("pyarrow").__version__,
        "device": str(device), "parameters": model.parameter_breakdown(),
        "best_checkpoint": str(artifacts_dir / "best.pt"), "best_val_metric": best_metric,
        "peak_vram_gb": torch.cuda.max_memory_allocated(device) / (1024 ** 3) if device.type == "cuda" else 0.0,
    }
    (artifacts_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    logger.info("Training complete; best checkpoint: %s", artifacts_dir / "best.pt")
    return artifacts_dir / "best.pt"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/default.yaml"))
    parser.add_argument("--data-dir", type=Path, default=Path("artifacts/split"))
    parser.add_argument("--artifacts-dir", type=Path, default=Path("artifacts/run_default"))
    parser.add_argument("--resume", type=Path)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    train(args.config, args.data_dir, args.artifacts_dir, args.resume, args.smoke)


if __name__ == "__main__":
    main()
