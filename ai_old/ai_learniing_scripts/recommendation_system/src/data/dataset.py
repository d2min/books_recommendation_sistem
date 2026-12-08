"""Compact NumPy-backed interactions and a worker-safe DataLoader."""
from __future__ import annotations

from pathlib import Path
import os
import warnings

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader, Dataset


class InteractionDataset(Dataset):
    def __init__(self, users: np.ndarray, books: np.ndarray, ratings: np.ndarray) -> None:
        if not (len(users) == len(books) == len(ratings)):
            raise ValueError("users, books, and ratings must have equal lengths")
        self.users = np.ascontiguousarray(users, dtype=np.int32)
        self.books = np.ascontiguousarray(books, dtype=np.int32)
        self.ratings = np.ascontiguousarray(ratings, dtype=np.float32)

    @classmethod
    def from_parquet(cls, path: str | Path, smoke_rows: int | None = None) -> "InteractionDataset":
        frame = pd.read_parquet(path, columns=["user_idx", "book_idx", "rating"])
        if smoke_rows is not None and smoke_rows > 0 and len(frame) > smoke_rows:
            frame = frame.iloc[:smoke_rows]
        return cls(frame["user_idx"].to_numpy(copy=False),
                   frame["book_idx"].to_numpy(copy=False),
                   frame["rating"].to_numpy(copy=False))

    def __len__(self) -> int:
        return len(self.ratings)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        return (torch.tensor(self.users[index], dtype=torch.long),
                torch.tensor(self.books[index], dtype=torch.long),
                torch.tensor(self.ratings[index], dtype=torch.float32))


def make_loader(dataset: InteractionDataset, batch_size: int, num_workers: int = 2,
                shuffle: bool = False, pin_memory: bool = True) -> DataLoader:
    if os.name == "nt" and num_workers:
        warnings.warn("Windows worker spawning duplicates in-memory NumPy arrays; using num_workers=0 to avoid RAM copies",
                      RuntimeWarning)
        num_workers = 0
    options = {"dataset": dataset, "batch_size": batch_size, "shuffle": shuffle,
               "num_workers": num_workers, "pin_memory": pin_memory}
    if num_workers:
        options.update(persistent_workers=True, prefetch_factor=2)
    return DataLoader(**options)
