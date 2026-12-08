import argparse

from scripts.build_model_files import build_model_files
from scripts.console import count_csv_rows, print_count_table
from scripts.filter_dataset import DATASET_DIR, DELIMITER, filter_dataset
from scripts.filter_single_user_books import filter_single_user_books
from scripts.map_isbn import map_isbn_indices
from scripts.openlibrary_metadata import enrich_books_with_open_library


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Filter users by their minimum number of distinct books."
    )
    parser.add_argument(
        "--min-books",
        type=int,
        default=10,
        help="Minimum number of distinct books per user (default: 5).",
    )
    args = parser.parse_args()

    input_rows = [
        (
            filename,
            count_csv_rows(DATASET_DIR / filename, DELIMITER),
        )
        for filename in ("Ratings.csv", "Users.csv", "Books.csv")
    ]
    print_count_table("INITIAL DATA", input_rows)

    remaining_rows = filter_dataset(min_books=args.min_books)
    remaining_ratings = filter_single_user_books()
    remaining_rows[0] = ("Ratings.csv", remaining_ratings)
    metadata_matches = enrich_books_with_open_library()
    rating_count_before_isbn_mapping = remaining_rows[0][1]
    mapped_isbns, remaining_ratings = map_isbn_indices()
    remaining_rows[0] = ("Ratings.csv", remaining_ratings)
    interaction_count, metadata_count = build_model_files()
    print_count_table("REMAINING AFTER FILTERING", remaining_rows)
    print(
        "Ratings removed (ISBN not in Books.csv): "
        f"{rating_count_before_isbn_mapping - remaining_ratings:,}"
    )
    print(f"Books with Open Library metadata: {metadata_matches:,}")
    print(f"ISBN identifiers mapped: {mapped_isbns:,}")
    print(f"Model interactions written: {interaction_count:,}")
    print(f"Model book metadata written: {metadata_count:,}")


if __name__ == "__main__":
    main()