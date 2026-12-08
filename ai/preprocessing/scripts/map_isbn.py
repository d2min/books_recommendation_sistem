import csv
import os
import tempfile
from pathlib import Path

from scripts.filter_dataset import DELIMITER, EXPORT_DIR

BOOKS_FILENAME = "Books.csv"
RATINGS_FILENAME = "Ratings.csv"
MAPPING_FILENAME = "ISBN_mapping.csv"


def _read_headers(reader: csv.reader, path: Path) -> list[str]:
    headers = next(reader, None)
    if not headers:
        raise ValueError(f"CSV-файл пуст или не содержит заголовок: {path}")
    return headers


def _isbn_index(headers: list[str], path: Path) -> int:
    for index, header in enumerate(headers):
        if header.strip().casefold() == "isbn":
            return index
    raise ValueError(f"В CSV не найден столбец ISBN: {path}")


def _validate_row(row: list[str], headers: list[str], path: Path, line: int) -> None:
    if len(row) != len(headers):
        raise ValueError(
            f"Некорректное число столбцов в {path}, строка {line}: "
            f"ожидалось {len(headers)}, получено {len(row)}."
        )


def _stage_encoded_csv(
    source_path: Path,
    isbn_to_index: dict[str, int],
    *,
    drop_unmapped: bool = False,
) -> tuple[Path, int]:
    temporary_path: Path | None = None
    try:
        with source_path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, delimiter=DELIMITER)
            headers = _read_headers(reader, source_path)
            isbn_index = _isbn_index(headers, source_path)

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                dir=source_path.parent,
                prefix=f".{source_path.name}.",
                suffix=".tmp",
                delete=False,
            ) as output:
                temporary_path = Path(output.name)
                writer = csv.writer(output, delimiter=DELIMITER)
                writer.writerow(headers)
                written_rows = 0
                for line, row in enumerate(reader, start=2):
                    _validate_row(row, headers, source_path, line)
                    isbn = row[isbn_index].strip()
                    if not isbn:
                        raise ValueError(
                            f"Пустой ISBN в {source_path}, строка {line}."
                        )
                    index = isbn_to_index.get(isbn)
                    if index is None:
                        if drop_unmapped:
                            continue
                        raise ValueError(
                            f"ISBN отсутствует в таблице соответствий: "
                            f"{isbn} ({source_path}, строка {line})."
                        )
                    row[isbn_index] = str(index)
                    writer.writerow(row)
                    written_rows += 1
        return temporary_path, written_rows
    except Exception:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise


def map_isbn_indices(export_dir: Path | None = None) -> tuple[int, int]:
    """Encode exported ISBNs and drop ratings whose ISBN has no book row."""
    export_dir = Path(export_dir or EXPORT_DIR)
    books_path = export_dir / BOOKS_FILENAME
    ratings_path = export_dir / RATINGS_FILENAME
    mapping_path = export_dir / MAPPING_FILENAME

    isbn_to_index: dict[str, int] = {}
    with books_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, delimiter=DELIMITER)
        headers = _read_headers(reader, books_path)
        isbn_index = _isbn_index(headers, books_path)
        for line, row in enumerate(reader, start=2):
            _validate_row(row, headers, books_path, line)
            isbn = row[isbn_index].strip()
            if not isbn:
                raise ValueError(f"Пустой ISBN в {books_path}, строка {line}.")
            if isbn not in isbn_to_index:
                isbn_to_index[isbn] = len(isbn_to_index) + 1

    staged_paths: list[tuple[Path, Path]] = []
    try:
        books_temporary, _ = _stage_encoded_csv(books_path, isbn_to_index)
        staged_paths.append((books_path, books_temporary))
        ratings_temporary, remaining_ratings = _stage_encoded_csv(
            ratings_path, isbn_to_index, drop_unmapped=True
        )
        staged_paths.append((ratings_path, ratings_temporary))

        temporary_mapping: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                dir=export_dir,
                prefix=f".{mapping_path.name}.",
                suffix=".tmp",
                delete=False,
            ) as output:
                temporary_mapping = Path(output.name)
                writer = csv.writer(output, delimiter=DELIMITER)
                writer.writerow(("Index", "ISBN"))
                writer.writerows(
                    (index, isbn) for isbn, index in isbn_to_index.items()
                )
            staged_paths.append((mapping_path, temporary_mapping))
        except Exception:
            if temporary_mapping is not None:
                temporary_mapping.unlink(missing_ok=True)
            raise

        for destination, temporary_path in staged_paths:
            os.replace(temporary_path, destination)
    finally:
        for _, temporary_path in staged_paths:
            temporary_path.unlink(missing_ok=True)

    return len(isbn_to_index), remaining_ratings
