import pandas as pd
import pytest

from src.data.split import split_frame


def tiny_frame():
    return pd.DataFrame([
        {"rating_key": n, "user_idx": user, "book_idx": book, "rating": 4}
        for user in range(3) for n, book in enumerate(range(user * 4, user * 4 + 4), start=user * 10)
    ])


def test_leave_one_out_split_is_disjoint_and_sized():
    train, val, test, meta = split_frame(tiny_frame())
    assert (len(train), len(val), len(test)) == (6, 3, 3)
    pairs = [set(map(tuple, part[["user_idx", "book_idx"]].to_numpy())) for part in (train, val, test)]
    assert not pairs[0] & pairs[1] and not pairs[0] & pairs[2] and not pairs[1] & pairs[2]
    assert meta["mode"] == "leave_one_out"


def test_tie_breaker_and_short_users_do_not_crash():
    frame = pd.DataFrame([
        {"rating_key": 1, "user_idx": 0, "book_idx": 1, "rating": 4},
        {"rating_key": 1, "user_idx": 0, "book_idx": 2, "rating": 5},
        {"rating_key": 2, "user_idx": 0, "book_idx": 3, "rating": 3},
        {"rating_key": 1, "user_idx": 1, "book_idx": 4, "rating": 4},
    ])
    train, val, test, _ = split_frame(frame)
    assert test.loc[0, "book_idx"] == 3
    assert 2 in set(val.book_idx)
    assert len(train) == 1


def test_global_split_rejects_empty_validation():
    with pytest.raises(ValueError, match="non-empty"):
        split_frame(tiny_frame().iloc[:2], mode="global_time_split")


def test_heldout_books_are_not_in_training_candidate_catalog():
    train, val, test, _ = split_frame(tiny_frame())
    candidates = set(train.book_idx)
    heldout = set(val.book_idx) | set(test.book_idx)
    assert not candidates & heldout
