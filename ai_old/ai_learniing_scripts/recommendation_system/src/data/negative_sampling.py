"""On-demand ranking negatives sampled outside all observed split pairs."""
from __future__ import annotations

from typing import Iterable

import numpy as np


class NegativeSampler:
    def __init__(self, num_books: int, train_pairs: Iterable[tuple[int, int]],
                 heldout_pairs: Iterable[tuple[int, int]] = (), popularity: np.ndarray | None = None,
                 popularity_weight: float = 0.0, seed: int = 42) -> None:
        if num_books <= 0 or not 0 <= popularity_weight <= 1:
            raise ValueError("num_books must be positive and popularity_weight in [0, 1]")
        self.num_books, self.rng = num_books, np.random.default_rng(seed)
        encoded_arrays = []
        for pairs in (train_pairs, heldout_pairs):
            def encode() -> Iterable[int]:
                for user, book in pairs:
                    user, book = int(user), int(book)
                    if user < 0 or not 0 <= book < num_books:
                        raise ValueError(f"Pair ({user}, {book}) is outside the valid index ranges")
                    yield user * num_books + book
            encoded_arrays.append(np.fromiter(encode(), dtype=np.int64))
        self.seen_codes = np.unique(np.concatenate(encoded_arrays))
        self.popularity_weight = popularity_weight
        if popularity is not None:
            if len(popularity) != num_books or np.any(popularity < 0):
                raise ValueError("popularity must be a non-negative vector of length num_books")
            weights = np.asarray(popularity, dtype=np.float64) + 1e-12
            self.popularity_prob = weights / weights.sum()
        else:
            self.popularity_prob = None

    def sample(self, users: np.ndarray, negatives_per_user: int = 4) -> np.ndarray:
        if negatives_per_user <= 0:
            raise ValueError("negatives_per_user must be positive")
        result = np.empty((len(users), negatives_per_user), dtype=np.int32)
        for row, raw_user in enumerate(users):
            user = int(raw_user)
            start = int(np.searchsorted(self.seen_codes, user * self.num_books))
            stop = int(np.searchsorted(self.seen_codes, (user + 1) * self.num_books))
            forbidden = self.seen_codes[start:stop] - user * self.num_books
            available = self.num_books - len(forbidden)
            if available <= 0:
                raise ValueError(f"User {user} has no eligible negative books")
            for column in range(negatives_per_user):
                for _ in range(1000):
                    use_pop = self.popularity_prob is not None and self.rng.random() < self.popularity_weight
                    book = int(self.rng.choice(self.num_books, p=self.popularity_prob if use_pop else None))
                    code_pos = np.searchsorted(self.seen_codes, user * self.num_books + book)
                    if code_pos == len(self.seen_codes) or self.seen_codes[code_pos] != user * self.num_books + book:
                        result[row, column] = book
                        break
                else:
                    candidates = np.setdiff1d(np.arange(self.num_books, dtype=np.int32),
                                              forbidden.astype(np.int32), assume_unique=True)
                    result[row, column] = int(self.rng.choice(candidates))
        return result
