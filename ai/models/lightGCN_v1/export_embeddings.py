import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from train_lightgcn import LightGCN, build_graph


SCRIPT_DIR = Path(__file__).resolve().parent
DATA_PATH = SCRIPT_DIR.parent / "datasets" / "train.csv"
EPOCH_DIR = SCRIPT_DIR / "epoch"
CHECKPOINT_PATH = EPOCH_DIR / "lightgcn_epoch_84.pth"
OUTPUT_PATH = SCRIPT_DIR / "final_collab_embeddings.pt"
EMBEDDING_DIM = 64
NUM_LAYERS = 3


def load_mapping(path: Path) -> dict[str, int]:
    """Загружает соответствие исходных ID плотным индексам."""
    with path.open("r", encoding="utf-8") as source:
        mapping_data = json.load(source)

    if not isinstance(mapping_data, dict) or any(
        not isinstance(key, str)
        or not isinstance(value, int)
        or isinstance(value, bool)
        for key, value in mapping_data.items()
    ):
        raise ValueError(f"Некорректный формат маппинга: {path}")

    mapping: dict[str, int] = mapping_data
    if sorted(mapping.values()) != list(range(len(mapping))):
        raise ValueError(f"Индексы в маппинге должны быть плотными: {path}")
    return mapping


def export_embeddings() -> None:
    """Загружает чекпоинт и сохраняет финальные эмбеддинги пользователей и книг."""
    user_mapping = load_mapping(EPOCH_DIR / "user_mapping.json")
    book_mapping = load_mapping(EPOCH_DIR / "book_mapping.json")
    num_users = len(user_mapping)
    num_books = len(book_mapping)

    # Читаем данные в том же формате и с теми же ID, что и при обучении.
    train_df = pd.read_csv(DATA_PATH, sep=";", dtype=str, keep_default_na=False)
    if list(train_df.columns) != ["user_id", "book_id"]:
        raise ValueError(f"Ожидались колонки user_id;book_id в файле {DATA_PATH}.")
    if train_df.empty:
        raise ValueError(f"Файл обучения не содержит взаимодействий: {DATA_PATH}")

    train_df["user_id"] = train_df["user_id"].str.strip()
    train_df["book_id"] = train_df["book_id"].str.strip()
    if (train_df == "").any().any():
        raise ValueError(f"Пустой user_id или book_id в {DATA_PATH}.")
    if not train_df["user_id"].isin(user_mapping).all():
        raise ValueError(f"train.csv содержит user_id вне маппинга: {DATA_PATH}")
    if not train_df["book_id"].isin(book_mapping).all():
        raise ValueError(f"train.csv содержит book_id вне маппинга: {DATA_PATH}")

    train_df["user_id"] = train_df["user_id"].map(user_mapping).astype(np.int64)
    train_df["book_id"] = train_df["book_id"].map(book_mapping).astype(np.int64)
    edge_index, edge_weight = build_graph(train_df, num_users, num_books)

    model = LightGCN(
        num_users=num_users,
        num_books=num_books,
        embedding_dim=EMBEDDING_DIM,
        num_layers=NUM_LAYERS,
    )
    model.load_state_dict(torch.load(CHECKPOINT_PATH, map_location="cpu"))
    model.eval()

    with torch.no_grad():
        user_embs, book_embs = model(edge_index, edge_weight)

    user_embs = user_embs.cpu()
    book_embs = book_embs.cpu()
    torch.save(
        {"user_embs": user_embs, "book_embs": book_embs},
        OUTPUT_PATH,
    )

    print(f"user_embs.shape: {user_embs.shape}")
    print(f"book_embs.shape: {book_embs.shape}")
    print(f"Эмбеддинги сохранены в: {OUTPUT_PATH}")


if __name__ == "__main__":
    export_embeddings()
