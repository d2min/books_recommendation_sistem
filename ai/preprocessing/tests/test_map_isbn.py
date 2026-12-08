import csv
import tempfile
import unittest
from pathlib import Path

from scripts.map_isbn import map_isbn_indices


class MapIsbnTests(unittest.TestCase):
    def test_maps_books_and_ratings_and_writes_reverse_mapping(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            export_dir = Path(temp_dir)
            books_path = export_dir / "Books.csv"
            ratings_path = export_dir / "Ratings.csv"
            books_path.write_text(
                "ISBN;Title\n959365;First\n235423;Second\n959365;Duplicate\n",
                encoding="utf-8",
            )
            ratings_path.write_text(
                "User-ID;ISBN;Rating\nu1;235423;5\nu2;959365;3\n",
                encoding="utf-8",
            )

            mapped_count, remaining_ratings = map_isbn_indices(export_dir)

            self.assertEqual(mapped_count, 2)
            self.assertEqual(remaining_ratings, 2)
            self.assertEqual(
                self._read_csv(books_path),
                [
                    ["ISBN", "Title"],
                    ["1", "First"],
                    ["2", "Second"],
                    ["1", "Duplicate"],
                ],
            )
            self.assertEqual(
                self._read_csv(ratings_path),
                [
                    ["User-ID", "ISBN", "Rating"],
                    ["u1", "2", "5"],
                    ["u2", "1", "3"],
                ],
            )
            self.assertEqual(
                self._read_csv(export_dir / "ISBN_mapping.csv"),
                [["Index", "ISBN"], ["1", "959365"], ["2", "235423"]],
            )

    def test_drops_ratings_for_isbns_without_a_book_row(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            export_dir = Path(temp_dir)
            books_path = export_dir / "Books.csv"
            ratings_path = export_dir / "Ratings.csv"
            books_path.write_text(
                "ISBN;Title\nA;Book A\n", encoding="utf-8"
            )
            ratings_path.write_text(
                "User-ID;ISBN;Rating\nu1;A;5\nu2;B;3\n",
                encoding="utf-8",
            )

            mapped_count, remaining_ratings = map_isbn_indices(export_dir)

            self.assertEqual(mapped_count, 1)
            self.assertEqual(remaining_ratings, 1)
            self.assertEqual(
                self._read_csv(ratings_path),
                [["User-ID", "ISBN", "Rating"], ["u1", "1", "5"]],
            )
            self.assertEqual(
                self._read_csv(export_dir / "ISBN_mapping.csv"),
                [["Index", "ISBN"], ["1", "A"]],
            )

    @staticmethod
    def _read_csv(path: Path) -> list[list[str]]:
        with path.open("r", encoding="utf-8", newline="") as source:
            return list(csv.reader(source, delimiter=";"))


if __name__ == "__main__":
    unittest.main()
