import numpy as np
import pytest
import torch

from src.data.negative_sampling import NegativeSampler
from src.evaluate import mask_seen_scores
from src.metrics import ranking_metrics
from src.models.ncf import NCF


def test_ranking_metrics_manual_example():
    scores = ranking_metrics([[7, 2, 5], [4, 1, 3], [2, 8, 9]],
                             [{7}, {3}, {2, 8}], [1, 3])
    assert scores["1"]["recall"] == pytest.approx(0.5)
    assert scores["3"]["recall"] == pytest.approx(1.0)
    assert scores["3"]["hit_rate"] == pytest.approx(1.0)
    assert scores["3"]["ndcg"] == pytest.approx(5 / 6)
    assert scores["3"]["mrr"] == pytest.approx((1 + 1 / 3 + 1) / 3)
    assert scores["3"]["precision"] == pytest.approx(4 / 9)


def test_seen_mask_hides_books():
    scores = torch.tensor([0.1, 0.9, 0.4, 0.8])
    masked = mask_seen_scores(scores, np.array([10, 11, 12, 13]), {11, 13})
    assert torch.isneginf(masked[1]) and torch.isneginf(masked[3])
    assert masked[0] == 0.1 and masked[2] == 0.4


def test_model_output_and_checkpoint_roundtrip(tmp_path):
    model = NCF(4, 5, embedding_dim=8, dropout=0.0, global_mean=3.8).eval()
    users, books = torch.tensor([0, 1]), torch.tensor([1, 4])
    first = model(users, books)
    assert first.shape == (2,) and first.dtype == torch.float32
    assert torch.isfinite(first).all()
    path = tmp_path / "model.pt"
    torch.save({"model": model.state_dict(), "epoch": 2, "best_metric": 0.8}, path)
    restored = NCF(4, 5, embedding_dim=8, dropout=0.0).eval()
    checkpoint = torch.load(path, weights_only=True)
    restored.load_state_dict(checkpoint["model"])
    assert checkpoint["epoch"] == 2
    assert torch.equal(first, restored(users, books))


def test_cached_pair_scoring_matches_forward():
    model = NCF(3, 4, embedding_dim=8, dropout=0.0).eval()
    users, books = torch.tensor([0, 2]), torch.tensor([3, 1])
    direct = model(users, books)
    cached = model.score_embedding_pairs(
        model.user_embedding(users), model.book_embedding(books),
        model.user_bias(users).squeeze(-1), model.book_bias(books).squeeze(-1))
    assert torch.allclose(direct, cached)


def test_negative_sampler_excludes_train_and_heldout():
    sampler = NegativeSampler(8, [(0, 1), (0, 3)], [(0, 5)], seed=7)
    sampled = sampler.sample(np.array([0]), negatives_per_user=20)[0]
    assert not set(sampled) & {1, 3, 5}
