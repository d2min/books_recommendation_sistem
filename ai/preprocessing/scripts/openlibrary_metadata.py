import csv
import json
import os
import re
import tempfile
import time
from http.client import IncompleteRead
from itertools import islice
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from scripts.console import ProgressBar, count_csv_rows

DELIMITER = ";"
BATCH_SIZE = 50
CHUNK_SIZE = 10_000
REQUEST_DELAY = 1.0
MAX_REQUEST_ATTEMPTS = 6
CACHE_CHECKPOINT_SIZE = 1_000
API_URL = "https://openlibrary.org/search.json"
BOOKS_PATH = Path(__file__).resolve().parents[1] / "export" / "Books.csv"
METADATA_COLUMNS = (
    "OpenLibraryDescription",
    "OpenLibraryFirstSentence",
    "OpenLibraryWorkURL",
)


def _column_index(headers: list[str], name: str) -> int:
    for index, header in enumerate(headers):
        if header.strip().casefold() == name.casefold():
            return index
    raise ValueError(f"В CSV не найден столбец {name}.")


def _normalized_isbn(isbn: str) -> str:
    return re.sub(r"[^0-9Xx]", "", isbn).upper()


def _read_cache(cache_path: Path) -> dict[str, dict[str, str]]:
    if not cache_path.exists():
        return {}
    with cache_path.open("r", encoding="utf-8") as source:
        cache = json.load(source)
    if not isinstance(cache, dict) or any(
        not isinstance(isbn, str) or not isinstance(metadata, dict)
        for isbn, metadata in cache.items()
    ):
        raise ValueError(f"Некорректный формат кэша Open Library: {cache_path}")
    return cache


def _write_cache(cache_path: Path, cache: dict[str, dict[str, str]]) -> None:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=cache_path.parent,
            prefix=f".{cache_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as output:
            temporary_path = Path(output.name)
            json.dump(cache, output, ensure_ascii=False)
        os.replace(temporary_path, cache_path)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, dict):
        return _text(value.get("value", ""))
    if isinstance(value, list):
        return " ".join(part for part in (_text(item) for item in value) if part)
    return ""


def _output_headers(headers: list[str]) -> tuple[list[str], dict[str, int]]:
    output_headers = list(headers)
    metadata_indexes: dict[str, int] = {}
    for column in METADATA_COLUMNS:
        existing_index = next(
            (
                index
                for index, header in enumerate(output_headers)
                if header.strip().casefold() == column.casefold()
            ),
            None,
        )
        if existing_index is None:
            metadata_indexes[column] = len(output_headers)
            output_headers.append(column)
        else:
            metadata_indexes[column] = existing_index
    return output_headers, metadata_indexes


def _extend_row(row: list[str], column_count: int) -> list[str]:
    return row + [""] * (column_count - len(row))


def _replace_csv_chunk(
    books_path: Path,
    headers: list[str],
    output_headers: list[str],
    start_row: int,
    updated_rows: list[list[str]],
) -> None:
    temporary_output: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=books_path.parent,
            prefix=f".{books_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as output:
            temporary_output = Path(output.name)
            writer = csv.writer(output, delimiter=DELIMITER)
            writer.writerow(output_headers)
            with books_path.open("r", encoding="utf-8-sig", newline="") as source:
                reader = csv.reader(source, delimiter=DELIMITER)
                current_headers = next(reader, None)
                if current_headers != headers:
                    raise ValueError(
                        f"Заголовок CSV изменился во время обработки: {books_path}"
                    )
                end_row = start_row + len(updated_rows)
                for row_index, row in enumerate(reader):
                    if len(row) != len(headers):
                        raise ValueError(
                            f"Некорректное число столбцов в {books_path}, "
                            f"строка {row_index + 2}: ожидалось {len(headers)}, "
                            f"получено {len(row)}."
                        )
                    if start_row <= row_index < end_row:
                        writer.writerow(updated_rows[row_index - start_row])
                    else:
                        writer.writerow(_extend_row(row, len(output_headers)))

        os.replace(temporary_output, books_path)
        temporary_output = None
    finally:
        if temporary_output is not None:
            temporary_output.unlink(missing_ok=True)


def _fetch_batch(isbns: list[str]) -> dict[str, dict[str, str]]:
    query = "isbn:(" + " OR ".join(isbns) + ")"
    parameters = urlencode(
        {
            "q": query,
            "fields": "key,isbn,description,first_sentence",
            "limit": 1000,
        }
    )
    contact = os.environ.get("OPENLIBRARY_CONTACT", "").strip()
    user_agent = "DiplomPreprocessing/1.0"
    if contact:
        user_agent = f"{user_agent} ({contact})"
    request = Request(
        f"{API_URL}?{parameters}",
        headers={"User-Agent": user_agent},
    )

    for attempt in range(MAX_REQUEST_ATTEMPTS):
        try:
            with urlopen(request, timeout=30) as response:
                payload = json.loads(response.read().decode("utf-8"))
            break
        except HTTPError as error:
            if error.code != 429 and not 500 <= error.code < 600:
                raise
            if attempt == MAX_REQUEST_ATTEMPTS - 1:
                raise RuntimeError(
                    f"Open Library API returned HTTP {error.code} after retries."
                ) from error
            retry_after = error.headers.get("Retry-After")
            delay = (
                float(retry_after)
                if retry_after and retry_after.isdigit()
                else 2**attempt
            )
            time.sleep(delay)
        except (URLError, IncompleteRead, TimeoutError, ConnectionError) as error:
            if attempt == MAX_REQUEST_ATTEMPTS - 1:
                raise RuntimeError(
                    "Open Library API returned an incomplete or unavailable "
                    "response after retries."
                ) from error
            time.sleep(2**attempt)

    docs = payload.get("docs") if isinstance(payload, dict) else None
    if not isinstance(docs, list):
        raise ValueError("Open Library API response does not contain a docs list.")
    num_found = payload.get("num_found", payload.get("numFound"))
    if isinstance(num_found, int) and num_found > len(docs):
        raise ValueError(
            "Open Library API response was truncated; reduce the ISBN batch size."
        )

    requested_isbns = set(isbns)
    results: dict[str, dict[str, str]] = {}
    for doc in docs:
        if not isinstance(doc, dict):
            raise ValueError("Open Library API returned an invalid book record.")
        doc_isbns = doc.get("isbn", [])
        if not isinstance(doc_isbns, list):
            raise ValueError("Open Library API returned an invalid ISBN list.")
        work_key = _text(doc.get("key", ""))
        metadata = {
            "description": _text(doc.get("description", "")),
            "first_sentence": _text(doc.get("first_sentence", "")),
            "url": f"https://openlibrary.org{work_key}" if work_key else "",
        }
        for isbn in doc_isbns:
            normalized = _normalized_isbn(str(isbn))
            if normalized not in requested_isbns:
                continue
            previous = results.get(normalized)
            score = (
                bool(metadata["description"]),
                bool(metadata["first_sentence"]),
                len(metadata["description"]),
                len(metadata["first_sentence"]),
            )
            previous_score = (
                bool(previous and previous["description"]),
                bool(previous and previous["first_sentence"]),
                len(previous["description"]) if previous else 0,
                len(previous["first_sentence"]) if previous else 0,
            )
            if previous is None or score > previous_score:
                results[normalized] = metadata

    for isbn in isbns:
        results.setdefault(isbn, {"description": "", "first_sentence": "", "url": ""})
    return results


def enrich_books_with_open_library(
    books_path: Path = BOOKS_PATH,
    cache_path: Path | None = None,
    batch_size: int = BATCH_SIZE,
    chunk_size: int = CHUNK_SIZE,
    request_delay: float = REQUEST_DELAY,
) -> int:
    """Enrich Books in checkpoints, saving after each chunk of rows."""
    books_path = Path(books_path)
    cache_path = Path(cache_path) if cache_path else books_path.with_name(
        "openlibrary_cache.json"
    )
    if batch_size < 1:
        raise ValueError("Размер пакета ISBN должен быть не меньше 1.")
    if chunk_size < 1:
        raise ValueError("Размер блока книг должен быть не меньше 1.")
    if request_delay < 0:
        raise ValueError("Задержка запросов не может быть отрицательной.")

    cache = _read_cache(cache_path)
    total_rows = count_csv_rows(books_path, DELIMITER)

    with books_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, delimiter=DELIMITER)
        headers = next(reader, None)
        if not headers:
            raise ValueError(f"CSV-файл пуст или не содержит заголовок: {books_path}")
        isbn_index = _column_index(headers, "ISBN")
        existing_metadata_indexes = {
            column: next(
                (
                    index
                    for index, header in enumerate(headers)
                    if header.strip().casefold() == column.casefold()
                ),
                None,
            )
            for column in METADATA_COLUMNS
        }
        complete_isbns: set[str] = set()
        existing_metadata: dict[str, dict[str, str]] = {}
        for line, row in enumerate(reader, start=2):
            if len(row) != len(headers):
                raise ValueError(
                    f"Некорректное число столбцов в {books_path}, строка {line}: "
                    f"ожидалось {len(headers)}, получено {len(row)}."
                )
            isbn = _normalized_isbn(row[isbn_index].strip())
            if not isbn:
                continue
            row_metadata = {
                key: row[index].strip() if index is not None else ""
                for column, key in zip(
                    METADATA_COLUMNS,
                    ("description", "first_sentence", "url"),
                )
                for index in (existing_metadata_indexes[column],)
            }
            if row_metadata["description"] or row_metadata["first_sentence"]:
                complete_isbns.add(isbn)
            if any(row_metadata.values()):
                stored_metadata = existing_metadata.setdefault(
                    isbn,
                    {"description": "", "first_sentence": "", "url": ""},
                )
                for key, value in row_metadata.items():
                    if value and not stored_metadata[key]:
                        stored_metadata[key] = value

    for isbn, existing in existing_metadata.items():
        if isbn in cache:
            for key, value in existing.items():
                if value and not cache[isbn].get(key):
                    cache[isbn][key] = value
        elif isbn in complete_isbns:
            cache[isbn] = existing

    matched_rows = 0
    processed_rows = 0
    last_request_at: float | None = None
    with ProgressBar("Updating Books.csv", total_rows) as progress:
        while True:
            with books_path.open("r", encoding="utf-8-sig", newline="") as source:
                reader = csv.reader(source, delimiter=DELIMITER)
                headers = next(reader, None)
                if not headers:
                    raise ValueError(
                        f"CSV-файл пуст или не содержит заголовок: {books_path}"
                    )
                for _ in range(processed_rows):
                    if next(reader, None) is None:
                        raise ValueError(
                            f"Файл изменился во время обработки: {books_path}"
                        )
                chunk = list(islice(reader, chunk_size))

            if not chunk:
                if processed_rows == 0:
                    output_headers, _ = _output_headers(headers)
                    if output_headers != headers:
                        _replace_csv_chunk(
                            books_path, headers, output_headers, 0, []
                        )
                break

            isbn_index = _column_index(headers, "ISBN")
            for line, row in enumerate(chunk, start=processed_rows + 2):
                if len(row) != len(headers):
                    raise ValueError(
                        f"Некорректное число столбцов в {books_path}, "
                        f"строка {line}: ожидалось {len(headers)}, "
                        f"получено {len(row)}."
                    )

            output_headers, metadata_indexes = _output_headers(headers)
            chunk_isbns = {
                _normalized_isbn(row[isbn_index].strip())
                for row in chunk
                if _normalized_isbn(row[isbn_index].strip())
            }
            pending_isbns = sorted(chunk_isbns - cache.keys())
            with ProgressBar(
                "Open Library lookup", len(pending_isbns)
            ) as lookup_progress:
                checkpointed_isbns = 0
                for start in range(0, len(pending_isbns), batch_size):
                    if last_request_at is not None and request_delay:
                        remaining_delay = request_delay - (
                            time.monotonic() - last_request_at
                        )
                        if remaining_delay > 0:
                            time.sleep(remaining_delay)
                    batch = pending_isbns[start : start + batch_size]
                    cache.update(_fetch_batch(batch))
                    last_request_at = time.monotonic()
                    completed_isbns = start + len(batch)
                    lookup_progress.update(completed_isbns)
                    if (
                        completed_isbns - checkpointed_isbns
                        >= CACHE_CHECKPOINT_SIZE
                        or completed_isbns == len(pending_isbns)
                    ):
                        _write_cache(cache_path, cache)
                        checkpointed_isbns = completed_isbns

            updated_rows: list[list[str]] = []
            for row in chunk:
                row = _extend_row(row, len(output_headers))
                isbn = _normalized_isbn(row[isbn_index].strip())
                metadata = cache.get(isbn, {})
                for column, key in zip(
                    METADATA_COLUMNS,
                    ("description", "first_sentence", "url"),
                ):
                    value = metadata.get(key, "")
                    if value:
                        row[metadata_indexes[column]] = value
                if any(
                    row[metadata_indexes[column]]
                    for column in METADATA_COLUMNS
                ):
                    matched_rows += 1
                updated_rows.append(row)

            _replace_csv_chunk(
                books_path,
                headers,
                output_headers,
                processed_rows,
                updated_rows,
            )
            processed_rows += len(chunk)
            progress.update(processed_rows)

    return matched_rows
