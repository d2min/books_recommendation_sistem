import csv
import io
import json
import ssl
import tempfile
import unittest
from http.client import IncompleteRead
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

from scripts.openlibrary_metadata import enrich_books_with_open_library


class IncompleteReadResponse(io.BytesIO):
    def read(self, *args: object, **kwargs: object) -> bytes:
        raise IncompleteRead(b"partial response", 100)


class OpenLibraryMetadataTests(unittest.TestCase):
    def test_enriches_books_and_caches_found_and_missing_isbns(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            books_path = root / "Books.csv"
            cache_path = root / "openlibrary_cache.json"
            books_path.write_text(
                "ISBN;Title\n"
                "9780002005012;Book A\n"
                "978-0-002-00501-2;Book A duplicate\n"
                "0000000000;Not found\n",
                encoding="utf-8",
            )
            response = io.BytesIO(
                json.dumps(
                    {
                        "docs": [
                            {
                                "key": "/works/OL1W",
                                "isbn": ["9780002005012"],
                                "description": {
                                    "type": "/type/text",
                                    "value": "A book description.",
                                },
                                "first_sentence": ["The first sentence."],
                            }
                        ]
                    }
                ).encode("utf-8")
            )

            with patch(
                "scripts.openlibrary_metadata.urlopen", return_value=response
            ) as urlopen:
                matched = enrich_books_with_open_library(
                    books_path,
                    cache_path,
                    batch_size=10,
                    request_delay=0,
                )
                self.assertEqual(matched, 2)

            with books_path.open("r", encoding="utf-8", newline="") as source:
                rows = list(csv.DictReader(source, delimiter=";"))
            self.assertEqual(rows[0]["OpenLibraryDescription"], "A book description.")
            self.assertEqual(rows[0]["OpenLibraryFirstSentence"], "The first sentence.")
            self.assertEqual(
                rows[0]["OpenLibraryWorkURL"], "https://openlibrary.org/works/OL1W"
            )
            self.assertEqual(rows[1]["OpenLibraryDescription"], "A book description.")
            self.assertEqual(rows[2]["OpenLibraryDescription"], "")
            self.assertEqual(urlopen.call_count, 1)

            with patch("scripts.openlibrary_metadata.urlopen") as second_urlopen:
                enrich_books_with_open_library(
                    books_path,
                    cache_path,
                    batch_size=10,
                    request_delay=0,
                )
            second_urlopen.assert_not_called()

    def test_api_error_does_not_replace_books_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            books_path = Path(temp_dir) / "Books.csv"
            original = "ISBN;Title\n0002005018;Clara Callan\n"
            books_path.write_text(original, encoding="utf-8")

            with patch(
                "scripts.openlibrary_metadata.urlopen",
                side_effect=URLError("network unavailable"),
            ), patch("scripts.openlibrary_metadata.time.sleep"):
                with self.assertRaises(RuntimeError):
                    enrich_books_with_open_library(
                        books_path,
                        batch_size=10,
                        request_delay=0,
                    )

            self.assertEqual(books_path.read_text(encoding="utf-8"), original)

    def test_retries_incomplete_api_response(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            books_path = Path(temp_dir) / "Books.csv"
            books_path.write_text(
                "ISBN;Title\n0002005018;Clara Callan\n",
                encoding="utf-8",
            )
            response = io.BytesIO(
                json.dumps(
                    {
                        "docs": [
                            {
                                "key": "/works/OL1W",
                                "isbn": ["0002005018"],
                                "description": "A description.",
                            }
                        ]
                    }
                ).encode("utf-8")
            )

            with patch(
                "scripts.openlibrary_metadata.urlopen",
                side_effect=[IncompleteReadResponse(), response],
            ) as urlopen, patch("scripts.openlibrary_metadata.time.sleep"):
                enrich_books_with_open_library(
                    books_path,
                    request_delay=0,
                )

            self.assertEqual(urlopen.call_count, 2)
            with books_path.open("r", encoding="utf-8", newline="") as source:
                rows = list(csv.DictReader(source, delimiter=";"))
            self.assertEqual(rows[0]["OpenLibraryDescription"], "A description.")

    def test_retries_transient_ssl_eof_beyond_initial_attempts(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            books_path = Path(temp_dir) / "Books.csv"
            books_path.write_text(
                "ISBN;Title\n0002005018;Clara Callan\n",
                encoding="utf-8",
            )
            response = io.BytesIO(
                json.dumps({"docs": [{"isbn": ["0002005018"]}]}).encode("utf-8")
            )
            ssl_error = URLError(ssl.SSLEOFError("unexpected EOF"))

            with patch(
                "scripts.openlibrary_metadata.urlopen",
                side_effect=[ssl_error, ssl_error, ssl_error, ssl_error, response],
            ) as urlopen, patch("scripts.openlibrary_metadata.time.sleep"):
                enrich_books_with_open_library(
                    books_path,
                    request_delay=0,
                )

            self.assertEqual(urlopen.call_count, 5)

    def test_reuses_existing_metadata_columns_without_duplicates(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            books_path = root / "Books.csv"
            books_path.write_text(
                "ISBN;OpenLibraryFirstSentence;Title;OpenLibraryDescription\n"
                "0002005018;;Clara Callan;\n",
                encoding="utf-8",
            )
            response = io.BytesIO(
                json.dumps(
                    {
                        "docs": [
                            {
                                "key": "/works/OL1W",
                                "isbn": ["0002005018"],
                                "description": "A description.",
                                "first_sentence": ["A sentence."],
                            }
                        ]
                    }
                ).encode("utf-8")
            )

            with patch(
                "scripts.openlibrary_metadata.urlopen", return_value=response
            ):
                enrich_books_with_open_library(
                    books_path,
                    root / "cache.json",
                    request_delay=0,
                )

            with books_path.open("r", encoding="utf-8", newline="") as source:
                reader = csv.DictReader(source, delimiter=";")
                rows = list(reader)
                self.assertEqual(
                    reader.fieldnames,
                    [
                        "ISBN",
                        "OpenLibraryFirstSentence",
                        "Title",
                        "OpenLibraryDescription",
                        "OpenLibraryWorkURL",
                    ],
                )
            self.assertEqual(rows[0]["OpenLibraryFirstSentence"], "A sentence.")
            self.assertEqual(rows[0]["OpenLibraryDescription"], "A description.")

    def test_skips_api_lookup_when_description_already_exists(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            books_path = Path(temp_dir) / "Books.csv"
            books_path.write_text(
                "ISBN;Title;OpenLibraryDescription\n"
                "0002005018;Clara Callan;Existing description\n",
                encoding="utf-8",
            )

            with patch("scripts.openlibrary_metadata.urlopen") as urlopen:
                matched = enrich_books_with_open_library(
                    books_path,
                    request_delay=0,
                )

            urlopen.assert_not_called()
            self.assertEqual(matched, 1)
            with books_path.open("r", encoding="utf-8", newline="") as source:
                rows = list(csv.DictReader(source, delimiter=";"))
            self.assertEqual(
                rows[0]["OpenLibraryDescription"],
                "Existing description",
            )
            self.assertEqual(rows[0]["OpenLibraryFirstSentence"], "")

    def test_saves_completed_chunks_before_processing_the_next_chunk(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            books_path = root / "Books.csv"
            cache_path = root / "openlibrary_cache.json"
            books_path.write_text(
                "ISBN;Title\n"
                "0002005018;Book A\n"
                "0002005026;Book B\n"
                "0002005034;Book C\n",
                encoding="utf-8",
            )
            first_chunk_metadata = {
                isbn: {
                    "description": f"Description for {isbn}",
                    "first_sentence": "",
                    "url": "",
                }
                for isbn in ("0002005018", "0002005026")
            }

            with patch(
                "scripts.openlibrary_metadata._fetch_batch",
                side_effect=[
                    first_chunk_metadata,
                    RuntimeError("API unavailable"),
                ],
            ):
                with self.assertRaisesRegex(RuntimeError, "API unavailable"):
                    enrich_books_with_open_library(
                        books_path,
                        cache_path,
                        chunk_size=2,
                        request_delay=0,
                    )

            with books_path.open("r", encoding="utf-8", newline="") as source:
                rows = list(csv.DictReader(source, delimiter=";"))
            self.assertEqual(
                rows[0]["OpenLibraryDescription"],
                "Description for 0002005018",
            )
            self.assertEqual(
                rows[1]["OpenLibraryDescription"],
                "Description for 0002005026",
            )
            self.assertEqual(rows[2]["OpenLibraryDescription"], "")
            self.assertTrue(cache_path.exists())

    def test_checkpoints_cache_during_large_lookup(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            books_path = root / "Books.csv"
            cache_path = root / "openlibrary_cache.json"
            isbns = [f"{number:010d}" for number in range(1_001)]
            books_path.write_text(
                "ISBN;Title\n"
                + "".join(f"{isbn};Book {index}\n" for index, isbn in enumerate(isbns)),
                encoding="utf-8",
            )

            def fetch_batch(batch: list[str]) -> dict[str, dict[str, str]]:
                if batch[0] == isbns[1_000]:
                    raise RuntimeError("API unavailable")
                return {
                    isbn: {"description": "", "first_sentence": "", "url": ""}
                    for isbn in batch
                }

            with patch(
                "scripts.openlibrary_metadata._fetch_batch",
                side_effect=fetch_batch,
            ):
                with self.assertRaisesRegex(RuntimeError, "API unavailable"):
                    enrich_books_with_open_library(
                        books_path,
                        cache_path,
                        batch_size=100,
                        chunk_size=1_001,
                        request_delay=0,
                    )

            cache = json.loads(cache_path.read_text(encoding="utf-8"))
            self.assertEqual(len(cache), 1_000)

            with patch(
                "scripts.openlibrary_metadata._fetch_batch",
                return_value={
                    isbns[1_000]: {
                        "description": "",
                        "first_sentence": "",
                        "url": "",
                    }
                },
            ) as mock_fetch:
                enrich_books_with_open_library(
                    books_path,
                    cache_path,
                    batch_size=100,
                    chunk_size=1_001,
                    request_delay=0,
                )
            mock_fetch.assert_called_once_with([isbns[1_000]])


if __name__ == "__main__":
    unittest.main()
