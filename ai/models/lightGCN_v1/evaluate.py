"""Оценка чекпоинтов LightGCN на валидационной выборке."""

import json
import re
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd
import torch
from torch import Tensor

from train_lightgcn import CONFIG, LightGCN, _load_user_positives, build_graph


MODEL_DIR = Path(__file__).resolve().parent
DATA_DIR = MODEL_DIR.parent / "datasets"
EPOCH_DIR = MODEL_DIR / "epoch"
CHECKPOINT_PATTERN = re.compile(r"lightgcn_epoch_(\d+)\.pth")
EVALUATION_BATCH_SIZE = 128


def dcg_at_k(relevance: Sequence[int], k: int) -> float:
    """Вычисляет discounted cumulative gain для списка релевантности."""
    values = np.asarray(relevance[:k], dtype=np.float64)
    if values.size == 0:
        return 0.0
    discounts = np.log2(np.arange(2, values.size + 2))
    return float(np.sum((np.power(2, values) - 1) / discounts))


def recall_at_k(
    recommended: Sequence[int], ground_truth: set[int], k: int
) -> float:
    """Возвращает долю найденных релевантных книг в первых k рекомендациях."""
    if not ground_truth:
        return 0.0
    return len(set(recommended[:k]) & ground_truth) / len(ground_truth)


def ndcg_at_k(
    recommended: Sequence[int], ground_truth: set[int], k: int
) -> float:
    """Вычисляет нормализованный discounted cumulative gain."""
    relevance = [1 if item in ground_truth else 0 for item in recommended[:k]]
    ideal_relevance = sorted(relevance, reverse=True)
    dcg = dcg_at_k(relevance, k)
    idcg = dcg_at_k(ideal_relevance, k)
    return dcg / idcg if idcg > 0 else 0.0


@torch.no_grad()
def evaluate_epoch(
    model: LightGCN,
    user_embs: Tensor,
    book_embs: Tensor,
    val_df: pd.DataFrame,
    train_positives: dict[int, set[int]],
    k_list: Sequence[int] = (10, 20),
) -> dict[str, float]:
    """Оценивает ранжирование книг для пользователей из валидационной выборки."""
    if not k_list or any(k <= 0 for k in k_list):
        raise ValueError("k_list должен содержать положительные значения.")
    if val_df.empty:
        raise ValueError("Валидационная выборка не содержит взаимодействий.")
    if book_embs.shape[0] == 0:
        raise ValueError("Модель не содержит эмбеддингов книг.")

    model.eval()
    metric_sums = {f"{name}@{k}": 0.0 for k in k_list for name in ("Recall", "NDCG")}
    max_k = min(max(k_list), book_embs.shape[0])
    ground_truth_by_user = {
        int(user_id): set(user_rows["book_id"].astype(int).tolist())
        for user_id, user_rows in val_df.groupby("user_id", sort=False)
    }
    user_ids = list(ground_truth_by_user)

    for batch_start in range(0, len(user_ids), EVALUATION_BATCH_SIZE):
        batch_user_ids = user_ids[
            batch_start : batch_start + EVALUATION_BATCH_SIZE
        ]
        batch_user_indices = torch.tensor(
            batch_user_ids, dtype=torch.long, device=user_embs.device
        )
        scores = torch.matmul(user_embs[batch_user_indices], book_embs.T)

        masked_user_rows: list[int] = []
        masked_book_indices: list[int] = []
        for row_index, user_id in enumerate(batch_user_ids):
            for book_id in train_positives.get(user_id, set()):
                masked_user_rows.append(row_index)
                masked_book_indices.append(book_id)
        if masked_user_rows:
            row_indices = torch.tensor(
                masked_user_rows, dtype=torch.long, device=scores.device
            )
            book_indices = torch.tensor(
                masked_book_indices, dtype=torch.long, device=scores.device
            )
            scores[row_indices, book_indices] = -torch.inf

        top_k_by_user = torch.topk(scores, k=max_k, dim=1).indices.cpu().tolist()
        for user_id, ranked_indices in zip(batch_user_ids, top_k_by_user):
            seen_books = train_positives.get(user_id, set())
            top_k_indices = [
                book_id for book_id in ranked_indices if book_id not in seen_books
            ]
            ground_truth = ground_truth_by_user[user_id]
            for k in k_list:
                metric_sums[f"Recall@{k}"] += recall_at_k(
                    top_k_indices, ground_truth, k
                )
                metric_sums[f"NDCG@{k}"] += ndcg_at_k(
                    top_k_indices, ground_truth, k
                )

    user_count = len(user_ids)
    return {name: score / user_count for name, score in metric_sums.items()}


def _load_mapping(path: Path) -> dict[str, int]:
    """Читает соответствия исходных строковых ID плотным индексам."""
    with path.open("r", encoding="utf-8") as source:
        raw_mapping = json.load(source)
    if not isinstance(raw_mapping, dict):
        raise ValueError(f"Ожидался JSON-словарь в файле {path}.")
    return {str(original_id): int(index) for original_id, index in raw_mapping.items()}


def _read_interactions(path: Path) -> pd.DataFrame:
    """Читает CSV с исходными строковыми ID и проверяет его структуру."""
    interactions = pd.read_csv(path, sep=";", dtype=str, keep_default_na=False)
    if list(interactions.columns) != ["user_id", "book_id"]:
        raise ValueError(f"Ожидались колонки user_id;book_id в файле {path}.")

    for column in ("user_id", "book_id"):
        interactions[column] = interactions[column].str.strip()
    if (interactions == "").any().any():
        raise ValueError(f"Пустой user_id или book_id в {path}.")
    return interactions


def _map_interactions(
    interactions: pd.DataFrame,
    user_mapping: dict[str, int],
    book_mapping: dict[str, int],
    *,
    allow_unmapped: bool,
) -> pd.DataFrame:
    """Заменяет исходные ID индексами; для val отбрасывает неизвестные ID."""
    mapped = interactions.copy()
    mapped["user_id"] = mapped["user_id"].map(user_mapping)
    mapped["book_id"] = mapped["book_id"].map(book_mapping)
    mapped = mapped.dropna(subset=["user_id", "book_id"]).copy()
    if not allow_unmapped and len(mapped) != len(interactions):
        raise ValueError("train.csv содержит ID, отсутствующие в mapping-файлах.")
    mapped["user_id"] = mapped["user_id"].astype(np.int64)
    mapped["book_id"] = mapped["book_id"].astype(np.int64)
    return mapped


def _checkpoint_files() -> list[tuple[int, Path]]:
    """Возвращает чекпоинты, отсортированные по номеру эпохи."""
    checkpoints: list[tuple[int, Path]] = []
    for path in EPOCH_DIR.glob("lightgcn_epoch_*.pth"):
        match = CHECKPOINT_PATTERN.fullmatch(path.name)
        if match is None:
            raise ValueError(f"Некорректное имя чекпоинта: {path.name}.")
        checkpoints.append((int(match.group(1)), path))
    checkpoints.sort(key=lambda checkpoint: checkpoint[0])
    if not checkpoints:
        raise FileNotFoundError(f"В папке {EPOCH_DIR} не найдены чекпоинты.")
    return checkpoints


def main() -> None:
    """Загружает данные, оценивает чекпоинты и выбирает лучшую эпоху."""
    user_mapping = _load_mapping(EPOCH_DIR / "user_mapping.json")
    book_mapping = _load_mapping(EPOCH_DIR / "book_mapping.json")
    if not user_mapping or not book_mapping:
        raise ValueError("Mapping-файлы не должны быть пустыми.")

    train_df = _map_interactions(
        _read_interactions(DATA_DIR / "train.csv"),
        user_mapping,
        book_mapping,
        allow_unmapped=False,
    )
    val_df = _map_interactions(
        _read_interactions(DATA_DIR / "val.csv"),
        user_mapping,
        book_mapping,
        allow_unmapped=True,
    )
    if val_df.empty:
        raise ValueError("val.csv пуст после применения mapping-файлов.")

    train_positives = _load_user_positives(
        DATA_DIR / "user_positives.json", user_mapping, book_mapping
    )
    num_users = len(user_mapping)
    num_books = len(book_mapping)
    edge_index, edge_weight = build_graph(train_df, num_users, num_books)

    device = torch.device(CONFIG["device"])
    edge_index = edge_index.to(device)
    edge_weight = edge_weight.to(device)
    model = LightGCN(
        num_users=num_users,
        num_books=num_books,
        embedding_dim=CONFIG["embedding_dim"],
        num_layers=CONFIG["num_layers"],
    ).to(device)

    epoch_metrics: list[tuple[int, dict[str, float]]] = []
    for epoch, checkpoint_path in _checkpoint_files():
        model.load_state_dict(torch.load(checkpoint_path, map_location=device))
        model.eval()
        with torch.no_grad():
            user_embs, book_embs = model(edge_index, edge_weight)
        metrics = evaluate_epoch(
            model, user_embs, book_embs, val_df, train_positives
        )
        epoch_metrics.append((epoch, metrics))
        print(
            f"Epoch {epoch} | Recall@10: {metrics['Recall@10']:.4f} "
            f"| NDCG@10: {metrics['NDCG@10']:.4f} "
            f"| Recall@20: {metrics['Recall@20']:.4f} "
            f"| NDCG@20: {metrics['NDCG@20']:.4f}"
        )

    best_epoch, best_metrics = max(
        epoch_metrics, key=lambda item: item[1]["NDCG@10"]
    )
    print(
        f"Лучшая эпоха: {best_epoch} с NDCG@10 = "
        f"{best_metrics['NDCG@10']:.4f}"
    )


if __name__ == "__main__":
    main()
