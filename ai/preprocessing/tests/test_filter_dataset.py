import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.filter_dataset import filter_dataset
from scripts.filter_single_user_books import filter_single_user_books


class FilterDatasetTests(unittest.TestCase):
    def test_keeps_users_with_enough_distinct_books_and_related_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            dataset_dir = root / "dataset"
            export_dir = root / "export"
            dataset_dir.mkdir()
            (dataset_dir / "Ratings.csv").write_text(
                "User-ID;ISBN;Rating\n"
                "u1;A;5\n"
                "u1;A;4\n"
                "u2;B;3\n"
                "u2;C;0\n"
                "u3;D;4\n",
                encoding="utf-8",
            )
            (dataset_dir / "Users.csv").write_text(
                "User-ID;Age\nu1;20\nu2;30\nu3;40\nu4;50\n",
                encoding="utf-8",
            )
            (dataset_dir / "Books.csv").write_text(
                "ISBN;Title\nA;Book A\nB;Book B\nC;Book C\nD;Book D\nX;Unused\n",
                encoding="utf-8",
            )

            with patch("scripts.filter_dataset.BATCH_SIZE", 2):
                summary = filter_dataset(2, dataset_dir, export_dir)

            self.assertEqual(
                summary,
                [
                    ("Ratings.csv", 2),
                    ("Users.csv", 1),
                    ("Books.csv", 2),
                ],
            )

            self.assertEqual(
                self._read_csv(export_dir / "Ratings.csv"),
                [
                    ["User-ID", "ISBN", "Rating"],
                    ["u2", "B", "3"],
                    ["u2", "C", "0"],
                ],
            )
            self.assertEqual(
                self._read_csv(export_dir / "Users.csv"),
                [["User-ID", "Age"], ["u2", "30"]],
            )
            self.assertEqual(
                self._read_csv(export_dir / "Books.csv"),
                [["ISBN", "Title"], ["B", "Book B"], ["C", "Book C"]],
            )

    def test_removes_ratings_for_books_with_only_one_distinct_user(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            ratings_path = Path(temp_dir) / "Ratings.csv"
            ratings_path.write_text(
                "User-ID;ISBN;Rating\n"
                "u1;A;5\n"
                "u1;A;4\n"
                "u2;A;3\n"
                "u1;B;2\n"
                "u3;C;1\n"
                "u4;C;5\n",
                encoding="utf-8",
            )

            with patch("scripts.filter_single_user_books.BATCH_SIZE", 2):
                remaining = filter_single_user_books(ratings_path)

            self.assertEqual(remaining, 5)
            self.assertEqual(
                self._read_csv(ratings_path),
                [
                    ["User-ID", "ISBN", "Rating"],
                    ["u1", "A", "5"],
                    ["u1", "A", "4"],
                    ["u2", "A", "3"],
                    ["u3", "C", "1"],
                    ["u4", "C", "5"],
                ],
            )

    @staticmethod
    def _read_csv(path: Path) -> list[list[str]]:
        with path.open("r", encoding="utf-8", newline="") as source:
            return list(csv.reader(source, delimiter=";"))


if __name__ == "__main__":
    unittest.main()
