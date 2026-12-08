import json
import logging
import time
from pathlib import Path
from typing import TypedDict

import numpy as np
import pandas as pd
import torch
from tqdm import tqdm
from torch import Tensor, nn
from torch.utils.data import DataLoader, TensorDataset
from torch_geometric.nn import MessagePassing


class Config(TypedDict):
    seed: int
    embedding_dim: int
    num_layers: int
    batch_size: int
    learning_rate: float
    epochs: int
    num_neg: int
    max_attempts: int
    device: str
    data_dir: Path
    checkpoint_dir: Path


CONFIG: Config = {
    "seed": 42,
    "embedding_dim": 64,
    "num_layers": 3,
    "batch_size": 2048,
    "learning_rate": 0.001,
    "epochs": 100,
    "num_neg": 1,
    "max_attempts": 100,
    "device": "cuda" if torch.cuda.is_available() else "cpu",
    "data_dir": Path(__file__).resolve().parents[1] / "datasets",
    "checkpoint_dir": Path(__file__).resolve().parent / "epoch",
}

torch.manual_seed(CONFIG["seed"])
np.random.seed(CONFIG["seed"])

LOGGER = logging.getLogger(__name__)


def build_graph(
    train_df: pd.DataFrame, num_users: int, num_books: int
) -> tuple[Tensor, Tensor]:
    """Строит симметричный нормализованный граф только из train-взаимодействий."""
    user_ids = torch.as_tensor(
        train_df["user_id"].to_numpy(dtype=np.int64), dtype=torch.long
    )
    book_ids = torch.as_tensor(
        train_df["book_id"].to_numpy(dtype=np.int64), dtype=torch.long
    ) + num_users

    if user_ids.numel() == 0:
        raise ValueError("Невозможно построить граф: train.csv не содержит взаимодействий.")
    if torch.any(user_ids < 0) or torch.any(user_ids >= num_users):
        raise ValueError("user_id в train.csv выходит за пределы num_users.")
    if torch.any(book_ids < num_users) or torch.any(book_ids >= num_users + num_books):
        raise ValueError("book_id в train.csv выходит за пределы num_books.")

    # Добавляем оба направления ребра, чтобы получить ненаправленный граф.
    edge_index = torch.stack(
        (
            torch.cat((user_ids, book_ids)),
            torch.cat((book_ids, user_ids)),
        )
    )
    degrees = torch.bincount(
        edge_index[0], minlength=num_users + num_books
    ).to(torch.float32)
    inverse_sqrt_degrees = degrees.clamp_min_(1).pow_(-0.5)
    edge_weight = inverse_sqrt_degrees[edge_index[0]] * inverse_sqrt_degrees[
        edge_index[1]
    ]
    return edge_index, edge_weight


def sample_negatives(
    user_ids_batch: Tensor,
    user_positives: dict[int, set[int]],
    num_books: int,
    num_neg: int = 1,
    max_attempts: int = 100,
) -> tuple[Tensor, Tensor]:
    """Сэмплирует негативы и маску, сохраняющую соответствие пользователей."""
    if num_books <= 0:
        raise ValueError("num_books должен быть положительным числом.")
    if num_neg <= 0 or max_attempts <= 0:
        raise ValueError("num_neg и max_attempts должны быть положительными.")

    users = user_ids_batch.detach().cpu().tolist()
    valid_mask = torch.zeros((len(users), num_neg), dtype=torch.bool)
    negative_ids: list[int] = []

    for batch_index, user_id in enumerate(users):
        positives = user_positives.get(int(user_id), set())
        for negative_index in range(num_neg):
            for _ in range(max_attempts):
                candidate = int(torch.randint(num_books, (1,)).item())
                if candidate not in positives:
                    negative_ids.append(candidate)
                    valid_mask[batch_index, negative_index] = True
                    break
            else:
                LOGGER.warning(
                    "Не удалось подобрать негатив для пользователя %s "
                    "за %s попыток; соответствующая пара будет пропущена.",
                    user_id,
                    max_attempts,
                )

    # Для обычного num_neg=1 маска имеет тот же размер, что и батч пользователей.
    if num_neg == 1:
        valid_mask = valid_mask.squeeze(1)
    return torch.tensor(negative_ids, dtype=torch.long), valid_mask


class BPRLoss(nn.Module):
    """Байесовская попарная функция потерь для ранжирования."""

    def forward(
        self, user_emb: Tensor, pos_book_emb: Tensor, neg_book_emb: Tensor
    ) -> Tensor:
        pos_score = (user_emb * pos_book_emb).sum(dim=-1)
        neg_score = (user_emb * neg_book_emb).sum(dim=-1)
        return -torch.log(torch.sigmoid(pos_score - neg_score) + 1e-8).mean()


class LightGCNConv(MessagePassing):
    """Передаёт взвешенные эмбеддинги соседей без линейных преобразований."""

    def __init__(self) -> None:
        super().__init__(aggr="add")

    def forward(self, x: Tensor, edge_index: Tensor, edge_weight: Tensor) -> Tensor:
        return self.propagate(edge_index, x=x, edge_weight=edge_weight)

    def message(self, x_j: Tensor, edge_weight: Tensor) -> Tensor:
        return x_j * edge_weight.unsqueeze(-1)


class LightGCN(nn.Module):
    """Усредняет исходные эмбеддинги и представления после каждого слоя."""

    def __init__(
        self,
        num_users: int,
        num_books: int,
        embedding_dim: int = 64,
        num_layers: int = 3,
    ) -> None:
        super().__init__()
        self.num_users = num_users
        self.user_embedding = nn.Embedding(num_users, embedding_dim)
        self.book_embedding = nn.Embedding(num_books, embedding_dim)
        nn.init.normal_(self.user_embedding.weight, std=0.1)
        nn.init.normal_(self.book_embedding.weight, std=0.1)
        self.convs = nn.ModuleList(
            LightGCNConv() for _ in range(num_layers)
        )

    def forward(self, edge_index: Tensor, edge_weight: Tensor) -> tuple[Tensor, Tensor]:
        embeddings = torch.cat(
            (self.user_embedding.weight, self.book_embedding.weight), dim=0
        )
        layer_embeddings = [embeddings]
        for conv in self.convs:
            embeddings = conv(embeddings, edge_index, edge_weight)
            layer_embeddings.append(embeddings)

        # Нулевой слой тоже участвует в усреднении.
        final_embeddings = torch.stack(layer_embeddings, dim=0).mean(dim=0)
        return (
            final_embeddings[: self.num_users],
            final_embeddings[self.num_users :],
        )


def _load_user_positives(
    path: Path,
    user_id_mapping: dict[str, int],
    book_id_mapping: dict[str, int],
) -> dict[int, set[int]]:
    """Загружает train-позитивы и преобразует исходные ID в плотные индексы."""
    with path.open("r", encoding="utf-8") as source:
        raw_positives = json.load(source)

    mapped_positives: dict[int, set[int]] = {}
    for original_user_id, original_book_ids in raw_positives.items():
        if original_user_id not in user_id_mapping:
            raise ValueError(
                f"user_positives.json содержит user_id вне train.csv: "
                f"{original_user_id}."
            )
        try:
            mapped_positives[user_id_mapping[original_user_id]] = {
                book_id_mapping[original_book_id]
                for original_book_id in original_book_ids
            }
        except KeyError as error:
            raise ValueError(
                f"user_positives.json содержит book_id вне train.csv: {error.args[0]}."
            ) from error
    return mapped_positives


def _save_mapping(mapping: dict[str, int], path: Path) -> None:
    """Сохраняет исходный ID → плотный индекс для последующего инференса."""
    with path.open("w", encoding="utf-8") as destination:
        json.dump(mapping, destination, ensure_ascii=False, indent=2)
        destination.write("\n")


def train() -> None:
    data_dir = CONFIG["data_dir"]
    required_files = (
        data_dir / "train.csv",
        data_dir / "val.csv",
        data_dir / "test.csv",
        data_dir / "user_positives.json",
    )
    for path in required_files:
        if not path.is_file():
            raise FileNotFoundError(f"Не найден обязательный файл: {path}")

    # Читаем для обучения только train; val и test проверяются лишь на наличие.
    train_df = pd.read_csv(
        required_files[0], sep=";", dtype=str, keep_default_na=False
    )
    if list(train_df.columns) != ["user_id", "book_id"]:
        raise ValueError(
            f"Ожидались колонки user_id;book_id в файле {required_files[0]}."
        )
    if train_df.empty:
        raise ValueError(f"Файл обучения не содержит взаимодействий: {required_files[0]}")

    train_df["user_id"] = train_df["user_id"].str.strip()
    train_df["book_id"] = train_df["book_id"].str.strip()
    if (train_df == "").any().any():
        raise ValueError(f"Пустой user_id или book_id в {required_files[0]}.")

    # Маппинг строится строго по train, не затрагивая val и test.
    user_id_mapping = {
        original_id: index
        for index, original_id in enumerate(sorted(train_df["user_id"].unique()))
    }
    book_id_mapping = {
        original_id: index
        for index, original_id in enumerate(sorted(train_df["book_id"].unique()))
    }
    train_df["user_id"] = train_df["user_id"].map(user_id_mapping).astype(np.int64)
    train_df["book_id"] = train_df["book_id"].map(book_id_mapping).astype(np.int64)
    num_users = len(user_id_mapping)
    num_books = len(book_id_mapping)
    user_positives = _load_user_positives(
        required_files[3], user_id_mapping, book_id_mapping
    )

    edge_index, edge_weight = build_graph(train_df, num_users, num_books)
    train_data = TensorDataset(
        torch.as_tensor(train_df["user_id"].to_numpy(), dtype=torch.long),
        torch.as_tensor(train_df["book_id"].to_numpy(), dtype=torch.long),
    )
    train_loader = DataLoader(
        train_data, batch_size=CONFIG["batch_size"], shuffle=True
    )

    device = torch.device(CONFIG["device"])
    edge_index = edge_index.to(device)
    edge_weight = edge_weight.to(device)
    model = LightGCN(
        num_users=num_users,
        num_books=num_books,
        embedding_dim=CONFIG["embedding_dim"],
        num_layers=CONFIG["num_layers"],
    ).to(device)
    optimizer = torch.optim.Adam(
        model.parameters(), lr=CONFIG["learning_rate"]
    )
    criterion = BPRLoss()
    checkpoint_dir = CONFIG["checkpoint_dir"]
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    _save_mapping(user_id_mapping, checkpoint_dir / "user_mapping.json")
    _save_mapping(book_id_mapping, checkpoint_dir / "book_mapping.json")

    print(f"Начинаем обучение на {CONFIG['epochs']} эпох.")
    for epoch in range(1, CONFIG["epochs"] + 1):
        model.train()
        start_time = time.time()
        total_loss = 0.0
        total_pairs = 0

        progress_bar = tqdm(
            train_loader, desc=f"Epoch {epoch}/{CONFIG['epochs']}"
        )
        for batch_user_ids, batch_book_ids in progress_bar:
            neg_ids, valid_mask = sample_negatives(
                batch_user_ids,
                user_positives,
                num_books,
                num_neg=CONFIG["num_neg"],
                max_attempts=CONFIG["max_attempts"],
            )
            flat_mask = valid_mask.reshape(-1)
            if not torch.any(flat_mask):
                continue

            repeated_user_ids = batch_user_ids.repeat_interleave(CONFIG["num_neg"])
            repeated_book_ids = batch_book_ids.repeat_interleave(CONFIG["num_neg"])
            valid_user_ids = repeated_user_ids[flat_mask].to(device)
            valid_book_ids = repeated_book_ids[flat_mask].to(device)
            valid_neg_ids = neg_ids.to(device)

            optimizer.zero_grad()
            user_embs, book_embs = model(edge_index, edge_weight)
            loss = criterion(
                user_embs[valid_user_ids],
                book_embs[valid_book_ids],
                book_embs[valid_neg_ids],
            )
            loss.backward()
            optimizer.step()
            progress_bar.set_postfix(loss=f"{loss.item():.4f}")

            pair_count = int(valid_neg_ids.numel())
            total_loss += loss.item() * pair_count
            total_pairs += pair_count

        if total_pairs == 0:
            raise RuntimeError(
                f"В эпохе {epoch} не удалось сформировать ни одной пары "
                "с найденным негативным примером."
            )

        elapsed = time.time() - start_time
        average_loss = total_loss / total_pairs
        checkpoint_path = checkpoint_dir / f"lightgcn_epoch_{epoch}.pth"
        torch.save(model.state_dict(), checkpoint_path)
        print(
            f"Epoch {epoch}, Loss: {average_loss:.4f}, Time: {elapsed:.2f}s"
        )


if __name__ == "__main__":
    train()