import json
import time
from pathlib import Path

import pandas as pd
import torch
from sentence_transformers import SentenceTransformer
from tqdm import tqdm


SCRIPT_DIR = Path(__file__).resolve().parent
METADATA_PATH = SCRIPT_DIR.parent / "datasets" / "books_metadata.csv"
MAPPING_PATH = SCRIPT_DIR / "epoch" / "book_mapping.json"
CONTENT_EMBEDDINGS_PATH = SCRIPT_DIR / "content_embeddings.pt"
COLLAB_EMBEDDINGS_PATH = SCRIPT_DIR / "final_collab_embeddings.pt"
PRIMARY_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"
FALLBACK_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384
BATCH_SIZE = 64


def load_book_mapping(path: Path) -> dict[str, int]:
    """Загружает исходные ID книг и проверяет плотность индексов."""
    with path.open("r", encoding="utf-8") as source:
        mapping_data = json.load(source)

    if not isinstance(mapping_data, dict) or any(
        not isinstance(book_id, str)
        or not isinstance(index, int)
        or isinstance(index, bool)
        for book_id, index in mapping_data.items()
    ):
        raise ValueError(f"Некорректный формат маппинга: {path}")

    mapping: dict[str, int] = mapping_data
    if sorted(mapping.values()) != list(range(len(mapping))):
        raise ValueError(f"Индексы в маппинге должны быть плотными: {path}")
    return mapping


def clean_text(value: object) -> str:
    """Преобразует значение метаданных в очищенную строку."""
    if pd.isna(value):
        return ""
    return str(value).strip()


def load_encoder(device: str) -> SentenceTransformer:
    """Загружает мультиязычную модель или английскую резервную модель."""
    try:
        return SentenceTransformer(PRIMARY_MODEL, device=device)
    except OSError as error:
        print(
            f"Не удалось загрузить {PRIMARY_MODEL}: {error}. "
            f"Пробуем {FALLBACK_MODEL}."
        )
    return SentenceTransformer(FALLBACK_MODEL, device=device)


def generate_content_embeddings() -> None:
    """Создает и сохраняет контентные эмбеддинги в порядке book_mapping."""
    start_time = time.perf_counter()
    book_mapping = load_book_mapping(MAPPING_PATH)
    num_books = len(book_mapping)

    metadata = pd.read_csv(
        METADATA_PATH,
        sep=";",
        dtype=str,
        keep_default_na=False,
    )
    required_columns = {"book_id", "description", "name"}
    if not required_columns.issubset(metadata.columns):
        missing_columns = sorted(required_columns.difference(metadata.columns))
        raise ValueError(
            f"В {METADATA_PATH} отсутствуют обязательные колонки: "
            f"{', '.join(missing_columns)}"
        )

    # Индексируем тексты заранее, чтобы сохранить строки и для книг без метаданных.
    texts_by_index: dict[int, str] = {}
    metadata_rows = metadata[["book_id", "name", "description"]].itertuples(
        index=False, name=None
    )
    for book_id_value, title_value, description_value in tqdm(
        metadata_rows,
        total=len(metadata),
        desc="Подготовка метаданных",
        unit="книга",
    ):
        book_id = clean_text(book_id_value)
        if book_id not in book_mapping:
            continue

        title = clean_text(title_value)
        description = clean_text(description_value)
        if len(description) < 10:
            description = ""

        if title:
            text = f"{title}. {description}".strip()
        else:
            text = description
        texts_by_index[book_mapping[book_id]] = text

    texts = [texts_by_index.get(index, "") for index in range(num_books)]
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = load_encoder(device)
    model_embedding_dim = model.get_sentence_embedding_dimension()
    if model_embedding_dim != EMBEDDING_DIM:
        raise ValueError(
            f"Ожидалась размерность эмбеддинга {EMBEDDING_DIM}, "
            f"получена {model_embedding_dim}."
        )

    embeddings = torch.empty((num_books, EMBEDDING_DIM), dtype=torch.float32)
    batch_starts = range(0, num_books, BATCH_SIZE)
    for start_index in tqdm(
        batch_starts,
        desc="Генерация эмбеддингов",
        unit="батч",
    ):
        end_index = min(start_index + BATCH_SIZE, num_books)
        batch_embeddings = model.encode(
            texts[start_index:end_index],
            batch_size=BATCH_SIZE,
            convert_to_tensor=True,
            show_progress_bar=False,
        )
        if tuple(batch_embeddings.shape) != (
            end_index - start_index,
            EMBEDDING_DIM,
        ):
            raise ValueError(
                f"Некорректная форма батча эмбеддингов: "
                f"{tuple(batch_embeddings.shape)}."
            )
        embeddings[start_index:end_index] = batch_embeddings.to(
            device="cpu", dtype=torch.float32
        )

    book_id_to_index = {
        index: book_id for book_id, index in book_mapping.items()
    }
    torch.save(
        {
            "embeddings": embeddings,
            "book_id_to_index": book_id_to_index,
        },
        CONTENT_EMBEDDINGS_PATH,
    )

    # Проверяем соответствие строк сохраненных эмбеддингов каталогу LightGCN.
    saved_content = torch.load(CONTENT_EMBEDDINGS_PATH, map_location="cpu")
    saved_collab = torch.load(COLLAB_EMBEDDINGS_PATH, map_location="cpu")
    if not isinstance(saved_content, dict) or not isinstance(
        saved_content.get("embeddings"), torch.Tensor
    ):
        raise ValueError(
            f"Некорректный формат файла: {CONTENT_EMBEDDINGS_PATH}"
        )
    if not isinstance(saved_collab, dict) or not isinstance(
        saved_collab.get("book_embs"), torch.Tensor
    ):
        raise ValueError(
            f"Некорректный формат файла: {COLLAB_EMBEDDINGS_PATH}"
        )

    content_rows = saved_content["embeddings"].shape[0]
    collab_rows = saved_collab["book_embs"].shape[0]
    if tuple(saved_content["embeddings"].shape) != (num_books, EMBEDDING_DIM):
        raise ValueError(
            f"Ожидалась форма контентных эмбеддингов "
            f"({num_books}, {EMBEDDING_DIM}), получена "
            f"{tuple(saved_content['embeddings'].shape)}."
        )
    if content_rows != collab_rows:
        raise ValueError(
            "Количество книг не совпадает: "
            f"content={content_rows}, collaborative={collab_rows}."
        )

    elapsed_time = time.perf_counter() - start_time
    print(f"Размер эмбеддингов: {tuple(embeddings.shape)}")
    print(
        f"Обработано книг: {num_books}; "
        f"книг с метаданными в маппинге: {len(texts_by_index)}"
    )
    print(f"Время выполнения: {elapsed_time:.2f} с")
    print(f"Файл сохранен: {CONTENT_EMBEDDINGS_PATH}")


if __name__ == "__main__":
    generate_content_embeddings()
