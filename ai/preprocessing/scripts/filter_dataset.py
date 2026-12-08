import csv
import sqlite3
import tempfile
from pathlib import Path
from typing import Callable

from scripts.console import ProgressBar, count_csv_rows

BATCH_SIZE = 10_000
DELIMITER = ";"
DATASET_DIR = Path(__file__).resolve().parents[2] / "dataset"
EXPORT_DIR = Path(__file__).resolve().parents[1] / "export"


def _column_index(headers: list[str], *names: str) -> int:
    normalized_headers = {
        header.strip().casefold().replace("_", "-").replace(" ", "-"): index
        for index, header in enumerate(headers)
    }
    for name in names:
        normalized_name = name.casefold().replace("_", "-").replace(" ", "-")
        if normalized_name in normalized_headers:
            return normalized_headers[normalized_name]
    raise ValueError(f"В CSV не найден столбец {', '.join(names)}.")


def _read_headers(reader: csv.reader, path: Path) -> list[str]:
    headers = next(reader, None)
    if not headers:
        raise ValueError(f"CSV-файл пуст или не содержит заголовок: {path}")
    return headers


def _validate_row(row: list[str], headers: list[str], path: Path, line: int) -> None:
    if len(row) != len(headers):
        raise ValueError(
            f"Некорректное число столбцов в {path}, строка {line}: "
            f"ожидалось {len(headers)}, получено {len(row)}."
        )


def _count_user_books(
    connection: sqlite3.Connection, ratings_path: Path, total_rows: int
) -> None:
    with ratings_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, delimiter=DELIMITER)
        headers = _read_headers(reader, ratings_path)
        user_index = _column_index(headers, "User-ID", "user_id")
        isbn_index = _column_index(headers, "ISBN")
        batch: list[tuple[str, str]] = []
        processed = 0

        with ProgressBar("Counting user-books", total_rows) as progress:
            for line, row in enumerate(reader, start=2):
                _validate_row(row, headers, ratings_path, line)
                user_id, isbn = row[user_index].strip(), row[isbn_index].strip()
                if not user_id or not isbn:
                    raise ValueError(
                        f"Пустой user_id или ISBN в {ratings_path}, строка {line}."
                    )
                batch.append((user_id, isbn))
                if len(batch) == BATCH_SIZE:
                    connection.executemany(
                        "INSERT OR IGNORE INTO user_books (user_id, isbn) "
                        "VALUES (?, ?)",
                        batch,
                    )
                    connection.commit()
                    processed += len(batch)
                    batch.clear()
                    progress.update(processed)

            if batch:
                connection.executemany(
                    "INSERT OR IGNORE INTO user_books (user_id, isbn) VALUES (?, ?)",
                    batch,
                )
                connection.commit()
                processed += len(batch)
            progress.update(processed)


def _filter_csv(
    connection: sqlite3.Connection,
    source_path: Path,
    output_path: Path,
    key_names: tuple[str, ...],
    lookup_table: str,
    on_kept: Callable[[list[list[str]]], None] | None = None,
) -> tuple[int, int]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    connection.execute("CREATE TEMP TABLE IF NOT EXISTS batch_keys (key TEXT PRIMARY KEY)")
    total_rows = count_csv_rows(source_path, DELIMITER)

    with source_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, delimiter=DELIMITER)
        headers = _read_headers(reader, source_path)
        key_index = _column_index(headers, *key_names)

        with output_path.open("w", encoding="utf-8", newline="") as output:
            csv.writer(output, delimiter=DELIMITER).writerow(headers)

        total_kept = 0
        total_checked = 0
        batch: list[list[str]] = []

        def write_batch(rows: list[list[str]]) -> None:
            nonlocal total_kept, total_checked
            if not rows:
                return

            connection.executemany(
                "INSERT OR IGNORE INTO batch_keys (key) VALUES (?)",
                ((row[key_index].strip(),) for row in rows),
            )
            kept_keys = {
                row[0]
                for row in connection.execute(
                    f"SELECT batch_keys.key FROM batch_keys "
                    f"JOIN {lookup_table} ON {lookup_table}.key = batch_keys.key"
                )
            }
            kept_rows = [row for row in rows if row[key_index].strip() in kept_keys]
            connection.execute("DELETE FROM batch_keys")

            if on_kept is not None:
                on_kept(kept_rows)
            if kept_rows:
                with output_path.open("a", encoding="utf-8", newline="") as output:
                    csv.writer(output, delimiter=DELIMITER).writerows(kept_rows)
            total_kept += len(kept_rows)
            total_checked += len(rows)
            progress.update(total_checked)

        with ProgressBar(f"Filtering {source_path.name}", total_rows) as progress:
            for line, row in enumerate(reader, start=2):
                _validate_row(row, headers, source_path, line)
                batch.append(row)
                if len(batch) == BATCH_SIZE:
                    write_batch(batch)
                    batch.clear()

            write_batch(batch)

    return total_checked, total_kept


def filter_dataset(
    min_books: int = 5,
    dataset_dir: Path | None = None,
    export_dir: Path | None = None,
) -> list[tuple[str, int]]:
    if min_books < 1:
        raise ValueError("Минимальное число книг должно быть не меньше 1.")

    dataset_dir = dataset_dir or DATASET_DIR
    export_dir = export_dir or EXPORT_DIR
    ratings_path = dataset_dir / "Ratings.csv"
    users_path = dataset_dir / "Users.csv"
    books_path = dataset_dir / "Books.csv"
    ratings_total = count_csv_rows(ratings_path, DELIMITER)

    with tempfile.TemporaryDirectory(prefix="ratings-filter-") as temp_dir:
        connection = sqlite3.connect(Path(temp_dir) / "filter.sqlite3")
        try:
            connection.execute(
                "CREATE TABLE user_books "
                "(user_id TEXT NOT NULL, isbn TEXT NOT NULL, "
                "PRIMARY KEY (user_id, isbn)) WITHOUT ROWID"
            )
            connection.execute(
                "CREATE TABLE eligible_users (key TEXT PRIMARY KEY) WITHOUT ROWID"
            )
            connection.execute(
                "CREATE TABLE eligible_books (key TEXT PRIMARY KEY) WITHOUT ROWID"
            )

            _count_user_books(connection, ratings_path, ratings_total)
            connection.execute(
                "INSERT INTO eligible_users (key) "
                "SELECT user_id FROM user_books "
                "GROUP BY user_id HAVING COUNT(*) >= ?",
                (min_books,),
            )
            connection.commit()

            with ratings_path.open("r", encoding="utf-8-sig", newline="") as source:
                ratings_headers = _read_headers(
                    csv.reader(source, delimiter=DELIMITER), ratings_path
                )
            ratings_isbn_index = _column_index(ratings_headers, "ISBN")

            def save_book_ids(rows: list[list[str]]) -> None:
                connection.executemany(
                    "INSERT OR IGNORE INTO eligible_books (key) VALUES (?)",
                    ((row[ratings_isbn_index].strip(),) for row in rows),
                )

            ratings_checked, ratings_kept = _filter_csv(
                connection,
                ratings_path,
                export_dir / "Ratings.csv",
                ("User-ID", "user_id"),
                "eligible_users",
                save_book_ids,
            )
            users_checked, users_kept = _filter_csv(
                connection,
                users_path,
                export_dir / "Users.csv",
                ("User-ID", "user_id"),
                "eligible_users",
            )
            books_checked, books_kept = _filter_csv(
                connection,
                books_path,
                export_dir / "Books.csv",
                ("ISBN",),
                "eligible_books",
            )
        finally:
            connection.close()

    return [
        ("Ratings.csv", ratings_kept),
        ("Users.csv", users_kept),
        ("Books.csv", books_kept),
    ]
