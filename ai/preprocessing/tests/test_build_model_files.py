import csv
import tempfile
import unittest
from pathlib import Path

from scripts.build_model_files import build_model_files


class BuildModelFilesTests(unittest.TestCase):
    def test_builds_model_files_and_removes_identical_book_duplicates(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            export_dir = Path(temp_dir)
            (export_dir / "Books.csv").write_text(
                "ISBN;Title;Author;Year;Publisher;OpenLibraryDescription;"
                "OpenLibraryFirstSentence;OpenLibraryWorkURL\n"
                "1;Book A;Author A;2001;Publisher A;Description A;Sentence A;"
                "https://example.test/a\n"
                "1;Book A;Author A;2001;Publisher A;Description A;Sentence A;"
                "https://example.test/a\n"
                "2;Book B;Author B;2002;Publisher B;Description B;;\n",
                encoding="utf-8",
            )
            (export_dir / "Ratings.csv").write_text(
                "User-ID;ISBN;Rating\nu1;1;5\nu2;2;3\n",
                encoding="utf-8",
            )

            interaction_count, metadata_count = build_model_files(export_dir)

            self.assertEqual((interaction_count, metadata_count), (2, 2))
            self.assertEqual(
                self._read_csv(export_dir / "interactions.csv"),
                [["user_id", "book_id"], ["u1", "1"], ["u2", "2"]],
            )
            self.assertEqual(
                self._read_csv(export_dir / "books_metadata.csv"),
                [
                    [
                        "book_id",
                        "description",
                        "name",
                        "Author",
                        "Year",
                        "Publisher",
                        "OpenLibraryFirstSentence",
                        "OpenLibraryWorkURL",
                    ],
                    [
                        "1",
                        "Description A",
                        "Book A",
                        "Author A",
                        "2001",
                        "Publisher A",
                        "Sentence A",
                        "https://example.test/a",
                    ],
                    [
                        "2",
                        "Description B",
                        "Book B",
                        "Author B",
                        "2002",
                        "Publisher B",
                        "",
                        "",
                    ],
                ],
            )

    def test_fails_when_interaction_book_id_has_no_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            export_dir = Path(temp_dir)
            (export_dir / "Books.csv").write_text(
                "ISBN;Title;OpenLibraryDescription\n1;Book A;Description A\n",
                encoding="utf-8",
            )
            (export_dir / "Ratings.csv").write_text(
                "User-ID;ISBN;Rating\nu1;2;5\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "отсутствует"):
                build_model_files(export_dir)

            self.assertFalse((export_dir / "interactions.csv").exists())
            self.assertFalse((export_dir / "books_metadata.csv").exists())

    @staticmethod
    def _read_csv(path: Path) -> list[list[str]]:
        with path.open("r", encoding="utf-8", newline="") as source:
            return list(csv.reader(source, delimiter=";"))


if __name__ == "__main__":
    unittest.main()
