import csv
import os
import sqlite3
import tempfile
from pathlib import Path

from scripts.console import (
    ProgressBar,
    count_csv_rows,
    print_count_table,
)

BATCH_SIZE = 10_000
DELIMITER = ";"
RATINGS_PATH = Path(__file__).resolve().parents[1] / "export" / "Ratings.csv"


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


def _count_users_per_book(
    connection: sqlite3.Connection,
    ratings_path: Path,
    isbn_index: int,
    user_index: int,
    total_rows: int,
) -> None:
    with ratings_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, delimiter=DELIMITER)
        headers = _read_headers(reader, ratings_path)
        batch: list[tuple[str, str]] = []

        processed = 0
        with ProgressBar("Counting book-raters", total_rows) as progress:
            for line, row in enumerate(reader, start=2):
                _validate_row(row, headers, ratings_path, line)
                isbn, user_id = row[isbn_index].strip(), row[user_index].strip()
                if not isbn or not user_id:
                    raise ValueError(
                        f"Пустой ISBN или user_id в {ratings_path}, строка {line}."
                    )
                batch.append((isbn, user_id))
                if len(batch) == BATCH_SIZE:
                    connection.executemany(
                        "INSERT OR IGNORE INTO book_users (isbn, user_id) VALUES (?, ?)",
                        batch,
                    )
                    connection.commit()
                    processed += len(batch)
                    batch.clear()
                    progress.update(processed)

            if batch:
                connection.executemany(
                    "INSERT OR IGNORE INTO book_users (isbn, user_id) VALUES (?, ?)",
                    batch,
                )
                connection.commit()
                processed += len(batch)
            progress.update(processed)


def filter_single_user_books(
    ratings_path: Path = RATINGS_PATH,
) -> int:
    """Remove ratings for books rated by only one distinct user, in place."""
    ratings_path = Path(ratings_path)
    total_rows = count_csv_rows(ratings_path, DELIMITER)
    with tempfile.TemporaryDirectory(prefix="ratings-book-filter-") as temp_dir:
        connection = sqlite3.connect(Path(temp_dir) / "filter.sqlite3")
        temporary_output: Path | None = None
        try:
            connection.execute(
                "CREATE TABLE book_users "
                "(isbn TEXT NOT NULL, user_id TEXT NOT NULL, "
                "PRIMARY KEY (isbn, user_id)) WITHOUT ROWID"
            )
            connection.execute(
                "CREATE TABLE eligible_books (isbn TEXT PRIMARY KEY) WITHOUT ROWID"
            )
            connection.execute(
                "CREATE TEMP TABLE batch_keys (isbn TEXT PRIMARY KEY) WITHOUT ROWID"
            )

            with ratings_path.open("r", encoding="utf-8-sig", newline="") as source:
                reader = csv.reader(source, delimiter=DELIMITER)
                headers = _read_headers(reader, ratings_path)
            isbn_index = _column_index(headers, "ISBN")
            user_index = _column_index(headers, "User-ID", "user_id")

            _count_users_per_book(
                connection, ratings_path, isbn_index, user_index, total_rows
            )
            connection.execute(
                "INSERT INTO eligible_books (isbn) "
                "SELECT isbn FROM book_users GROUP BY isbn HAVING COUNT(*) > 1"
            )
            connection.commit()

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                dir=ratings_path.parent,
                prefix=f".{ratings_path.name}.",
                suffix=".tmp",
                delete=False,
            ) as output:
                temporary_output = Path(output.name)
                writer = csv.writer(output, delimiter=DELIMITER)
                writer.writerow(headers)
                with ratings_path.open(
                    "r", encoding="utf-8-sig", newline=""
                ) as source:
                    reader = csv.reader(source, delimiter=DELIMITER)
                    _read_headers(reader, ratings_path)
                    processed = 0
                    removed = 0
                    batch: list[list[str]] = []

                    def write_batch(rows: list[list[str]]) -> None:
                        nonlocal removed
                        if not rows:
                            return
                        connection.executemany(
                            "INSERT OR IGNORE INTO batch_keys (isbn) VALUES (?)",
                            ((row[isbn_index].strip(),) for row in rows),
                        )
                        eligible_isbns = {
                            result[0]
                            for result in connection.execute(
                                "SELECT batch_keys.isbn FROM batch_keys "
                                "JOIN eligible_books "
                                "ON eligible_books.isbn = batch_keys.isbn"
                            )
                        }
                        connection.execute("DELETE FROM batch_keys")
                        kept_rows = [
                            row for row in rows
                            if row[isbn_index].strip() in eligible_isbns
                        ]
                        writer.writerows(kept_rows)
                        removed += len(rows) - len(kept_rows)

                    with ProgressBar(
                        "Filtering single-rater books", total_rows
                    ) as progress:
                        for line, row in enumerate(reader, start=2):
                            _validate_row(row, headers, ratings_path, line)
                            processed += 1
                            batch.append(row)
                            if len(batch) == BATCH_SIZE:
                                write_batch(batch)
                                batch.clear()
                                progress.update(processed)
                        write_batch(batch)
                        progress.update(processed)

            os.replace(temporary_output, ratings_path)
            temporary_output = None
            return processed - removed
        finally:
            connection.close()
            if temporary_output is not None:
                temporary_output.unlink(missing_ok=True)


if __name__ == "__main__":
    remaining = filter_single_user_books()
    print_count_table("REMAINING AFTER FILTERING", [("Ratings.csv", remaining)])
