import csv
import json
import os
import random
import tempfile
from pathlib import Path

DELIMITER = ";"
SEED = 42
INPUT_PATH = Path(__file__).resolve().parents[1] / "datasets" / "interactions.csv"
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "datasets"


def _read_interactions(input_path: Path) -> dict[str, list[str]]:
    interactions_by_user: dict[str, list[str]] = {}
    seen_pairs: set[tuple[str, str]] = set()

    with input_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, delimiter=DELIMITER)
        headers = next(reader, None)
        if headers != ["user_id", "book_id"]:
            raise ValueError(
                f"Ожидался заголовок user_id;book_id в {input_path}."
            )

        for line, row in enumerate(reader, start=2):
            if len(row) != 2:
                raise ValueError(
                    f"Ожидалось 2 столбца в {input_path}, строка {line}; "
                    f"получено {len(row)}."
                )
            user_id, book_id = (value.strip() for value in row)
            if not user_id or not book_id:
                raise ValueError(
                    f"Пустой user_id или book_id в {input_path}, строка {line}."
                )
            pair = (user_id, book_id)
            if pair in seen_pairs:
                raise ValueError(
                    f"Повторная пара user_id;book_id в {input_path}, "
                    f"строка {line}: {user_id};{book_id}."
                )
            seen_pairs.add(pair)
            interactions_by_user.setdefault(user_id, []).append(book_id)

    if not interactions_by_user:
        raise ValueError(f"Нет взаимодействий для разделения: {input_path}.")
    return interactions_by_user


def _temporary_path(directory: Path, filename: str) -> Path:
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        newline="",
        dir=directory,
        prefix=f".{filename}.",
        suffix=".tmp",
        delete=False,
    ) as temporary_file:
        return Path(temporary_file.name)


def split_interactions(
    input_path: Path = INPUT_PATH,
    output_dir: Path = OUTPUT_DIR,
    seed: int = SEED,
) -> dict[str, int]:
    """Split each user's interactions into train, validation, and test files."""
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    interactions_by_user = _read_interactions(input_path)
    rng = random.Random(seed)
    splits: dict[str, list[tuple[str, str]]] = {
        "train": [],
        "val": [],
        "test": [],
    }

    for user_id, book_ids in interactions_by_user.items():
        rng.shuffle(book_ids)
        val_count = len(book_ids) // 10
        test_count = len(book_ids) // 10
        train_count = len(book_ids) - val_count - test_count
        splits["train"].extend((user_id, book_id) for book_id in book_ids[:train_count])
        splits["val"].extend(
            (user_id, book_id)
            for book_id in book_ids[train_count : train_count + val_count]
        )
        splits["test"].extend(
            (user_id, book_id) for book_id in book_ids[train_count + val_count :]
        )

    for interactions in splits.values():
        rng.shuffle(interactions)

    user_positives: dict[str, list[str]] = {}
    for user_id, book_id in splits["train"]:
        user_positives.setdefault(user_id, []).append(book_id)

    temporary_paths: list[tuple[Path, Path]] = []
    try:
        for split_name in ("train", "val", "test"):
            destination = output_dir / f"{split_name}.csv"
            temporary_path = _temporary_path(output_dir, destination.name)
            temporary_paths.append((destination, temporary_path))
            with temporary_path.open("w", encoding="utf-8", newline="") as output:
                writer = csv.writer(output, delimiter=DELIMITER)
                writer.writerow(("user_id", "book_id"))
                writer.writerows(splits[split_name])

        positives_path = output_dir / "user_positives.json"
        temporary_path = _temporary_path(output_dir, positives_path.name)
        temporary_paths.append((positives_path, temporary_path))
        with temporary_path.open("w", encoding="utf-8", newline="") as output:
            json.dump(user_positives, output, ensure_ascii=False, indent=2)
            output.write("\n")

        for destination, temporary_path in temporary_paths:
            os.replace(temporary_path, destination)
    finally:
        for _, temporary_path in temporary_paths:
            temporary_path.unlink(missing_ok=True)

    return {name: len(interactions) for name, interactions in splits.items()}


def main() -> None:
    counts = split_interactions()
    print(
        "Split complete: "
        f"train={counts['train']}, val={counts['val']}, test={counts['test']}."
    )
    print(f"Files saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()