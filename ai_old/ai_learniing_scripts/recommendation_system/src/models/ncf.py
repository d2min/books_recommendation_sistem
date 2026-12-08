"""Neural Collaborative Filtering regression model."""
from __future__ import annotations

import torch
from torch import nn


class NCF(nn.Module):
    def __init__(self, num_users: int, num_books: int, embedding_dim: int = 64,
                 dropout: float = 0.15, model_name: str = "ncf",
                 global_mean: float = 3.5) -> None:
        super().__init__()
        if model_name not in {"ncf", "mf_only"}:
            raise ValueError(f"Unsupported model '{model_name}'; available: ncf, mf_only")
        if min(num_users, num_books, embedding_dim) <= 0:
            raise ValueError("num_users, num_books, and embedding_dim must be positive")
        if not 0 <= dropout < 1:
            raise ValueError("dropout must be in [0, 1)")
        self.num_users, self.num_books = num_users, num_books
        self.embedding_dim, self.model_name = embedding_dim, model_name
        self.user_embedding = nn.Embedding(num_users, embedding_dim)
        self.book_embedding = nn.Embedding(num_books, embedding_dim)
        self.user_bias = nn.Embedding(num_users, 1)
        self.book_bias = nn.Embedding(num_books, 1)
        self.global_bias = nn.Parameter(torch.tensor(float(global_mean)))
        self.mlp = nn.Sequential(
            nn.Linear(2 * embedding_dim, 128), nn.ReLU(), nn.Dropout(dropout),
            nn.Linear(128, 64), nn.ReLU(), nn.Dropout(dropout),
            nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 1),
        )
        self.ranking_head = nn.Linear(2 * embedding_dim, 1)
        self.reset_parameters()

    def reset_parameters(self) -> None:
        nn.init.normal_(self.user_embedding.weight, std=0.01)
        nn.init.normal_(self.book_embedding.weight, std=0.01)
        nn.init.zeros_(self.user_bias.weight)
        nn.init.zeros_(self.book_bias.weight)
        for module in self.mlp.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                nn.init.zeros_(module.bias)
        nn.init.xavier_uniform_(self.ranking_head.weight)
        nn.init.zeros_(self.ranking_head.bias)

    def forward(self, user_idx: torch.Tensor, book_idx: torch.Tensor) -> torch.Tensor:
        user_vec = self.user_embedding(user_idx.long())
        book_vec = self.book_embedding(book_idx.long())
        return self.score_embedding_pairs(
            user_vec, book_vec, self.user_bias(user_idx.long()).squeeze(-1),
            self.book_bias(book_idx.long()).squeeze(-1))

    def get_embeddings(self) -> tuple[torch.Tensor, torch.Tensor]:
        """Return user and book tables once for export or batched scoring."""
        return self.user_embedding.weight, self.book_embedding.weight

    def forward_logits(self, user_idx: torch.Tensor, book_idx: torch.Tensor) -> torch.Tensor:
        """Independent BCE logits for an explicitly selected sampled-ranking experiment."""
        user_idx, book_idx = user_idx.long(), book_idx.long()
        return self.score_embedding_pairs(
            self.user_embedding(user_idx), self.book_embedding(book_idx),
            self.user_bias(user_idx).squeeze(-1), self.book_bias(book_idx).squeeze(-1),
            ranking=True)

    def score_embedding_pairs(self, user_vec: torch.Tensor, book_vec: torch.Tensor,
                              user_bias: torch.Tensor, book_bias: torch.Tensor,
                              ranking: bool = False) -> torch.Tensor:
        if self.model_name == "mf_only":
            return ((user_vec * book_vec).sum(dim=-1) + self.global_bias + user_bias + book_bias).float()
        pair = torch.cat((user_vec, book_vec), dim=-1)
        if ranking:
            return self.ranking_head(pair).squeeze(-1).float()
        return (self.mlp(pair).squeeze(-1) + self.global_bias + user_bias + book_bias).float()

    def parameter_breakdown(self) -> dict[str, int]:
        embeddings = self.user_embedding.weight.numel() + self.book_embedding.weight.numel()
        biases = self.user_bias.weight.numel() + self.book_bias.weight.numel() + self.global_bias.numel()
        mlp = sum(parameter.numel() for parameter in self.mlp.parameters())
        ranking_head = sum(parameter.numel() for parameter in self.ranking_head.parameters())
        return {"embeddings": embeddings, "biases": biases, "mlp": mlp, "ranking_head": ranking_head,
                "total": sum(parameter.numel() for parameter in self.parameters())}
