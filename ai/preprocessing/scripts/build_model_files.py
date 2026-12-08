import csv
import os
import tempfile
from pathlib import Path

from scripts.filter_dataset import DELIMITER, EXPORT_DIR

BOOKS_FILENAME = "Books.csv"
RATINGS_FILENAME = "Ratings.csv"
INTERACTIONS_FILENAME = "interactions.csv"
BOOKS_METADATA_FILENAME = "books_metadata.csv"


def _read_headers(reader: csv.reader, path: Path) -> list[str]:
    headers = next(reader, None)
    if not headers:
        raise ValueError(f"CSV-файл пуст или не содержит заголовок: {path}")
    return headers


def _column_index(headers: list[str], path: Path, *names: str) -> int:
    normalized_headers = {
        header.strip().casefold().replace("_", "-").replace(" ", "-"): index
        for index, header in enumerate(headers)
    }
    for name in names:
        normalized_name = name.casefold().replace("_", "-").replace(" ", "-")
        if normalized_name in normalized_headers:
            return normalized_headers[normalized_name]
    raise ValueError(f"В CSV не найден столбец {', '.join(names)}: {path}")


def _validate_row(row: list[str], headers: list[str], path: Path, line: int) -> None:
    if len(row) != len(headers):
        raise ValueError(
            f"Некорректное число столбцов в {path}, строка {line}: "
            f"ожидалось {len(headers)}, получено {len(row)}."
        )


def _temporary_csv_path(directory: Path, filename: str) -> Path:
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        newline="",
        dir=directory,
        prefix=f".{filename}.",
        suffix=".tmp",
        delete=False,
    ) as output:
        return Path(output.name)


def build_model_files(export_dir: Path | None = None) -> tuple[int, int]:
    """Create model interactions and book metadata CSV files from the export."""
    export_dir = Path(export_dir or EXPORT_DIR)
    books_path = export_dir / BOOKS_FILENAME
    ratings_path = export_dir / RATINGS_FILENAME
    interactions_path = export_dir / INTERACTIONS_FILENAME
    metadata_path = export_dir / BOOKS_METADATA_FILENAME
    temporary_paths: list[tuple[Path, Path]] = []

    try:
        with books_path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, delimiter=DELIMITER)
            book_headers = _read_headers(reader, books_path)
            book_id_index = _column_index(book_headers, books_path, "ISBN", "book_id")
            title_index = _column_index(book_headers, books_path, "Title", "name")
            description_index = _column_index(
                book_headers, books_path, "OpenLibraryDescription", "description"
            )
            excluded_indexes = {book_id_index, title_index, description_index}
            extra_indexes = [
                index for index in range(len(book_headers))
                if index not in excluded_indexes
            ]
            metadata_headers = ["book_id", "description", "name"] + [
                book_headers[index].strip() for index in extra_indexes
            ]
            normalized_output_headers = [
                header.casefold() for header in metadata_headers
            ]
            if len(set(normalized_output_headers)) != len(metadata_headers):
                raise ValueError(
                    f"В CSV есть конфликтующие названия столбцов: {books_path}"
                )

            metadata_temporary = _temporary_csv_path(export_dir, metadata_path.name)
            temporary_paths.append((metadata_path, metadata_temporary))
            rows_by_book_id: dict[str, tuple[str, ...]] = {}
            metadata_count = 0
            with metadata_temporary.open(
                "w", encoding="utf-8", newline=""
            ) as output:
                writer = csv.writer(output, delimiter=DELIMITER)
                writer.writerow(metadata_headers)
                for line, row in enumerate(reader, start=2):
                    _validate_row(row, book_headers, books_path, line)
                    book_id = row[book_id_index].strip()
                    if not book_id:
                        raise ValueError(
                            f"Пустой book_id в {books_path}, строка {line}."
                        )
                    metadata_row = tuple(
                        [book_id, row[description_index], row[title_index]]
                        + [row[index] for index in extra_indexes]
                    )
                    previous_row = rows_by_book_id.get(book_id)
                    if previous_row is not None:
                        if previous_row != metadata_row:
                            raise ValueError(
                                f"Для book_id {book_id} найдены разные записи "
                                f"в {books_path}."
                            )
                        continue
                    rows_by_book_id[book_id] = metadata_row
                    writer.writerow(metadata_row)
                    metadata_count += 1

        with ratings_path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, delimiter=DELIMITER)
            rating_headers = _read_headers(reader, ratings_path)
            user_id_index = _column_index(
                rating_headers, ratings_path, "User-ID", "user_id"
            )
            rating_book_id_index = _column_index(
                rating_headers, ratings_path, "ISBN", "book_id"
            )
            interactions_temporary = _temporary_csv_path(
                export_dir, interactions_path.name
            )
            temporary_paths.append((interactions_path, interactions_temporary))
            interaction_count = 0
            with interactions_temporary.open(
                "w", encoding="utf-8", newline=""
            ) as output:
                writer = csv.writer(output, delimiter=DELIMITER)
                writer.writerow(("user_id", "book_id"))
                for line, row in enumerate(reader, start=2):
                    _validate_row(row, rating_headers, ratings_path, line)
                    user_id = row[user_id_index].strip()
                    book_id = row[rating_book_id_index].strip()
                    if not user_id or not book_id:
                        raise ValueError(
                            f"Пустой user_id или book_id в {ratings_path}, "
                            f"строка {line}."
                        )
                    if book_id not in rows_by_book_id:
                        raise ValueError(
                            f"book_id {book_id} из {ratings_path}, строка {line}, "
                            f"отсутствует в {metadata_path}."
                        )
                    writer.writerow((user_id, book_id))
                    interaction_count += 1

        for destination, temporary_path in temporary_paths:
            os.replace(temporary_path, destination)
        return interaction_count, metadata_count
    finally:
        for _, temporary_path in temporary_paths:
            temporary_path.unlink(missing_ok=True)
