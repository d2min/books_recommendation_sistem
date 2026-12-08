import csv
import sys
from pathlib import Path


CountRow = tuple[str, int]


def count_csv_rows(path: Path, delimiter: str) -> int:
    total_bytes = path.stat().st_size
    processed_bytes = 0
    next_update = 64 * 1024

    with path.open("r", encoding="utf-8-sig", newline="") as source:
        with ProgressBar(f"Preparing {path.name}", total_bytes) as progress:

            def read_lines():
                nonlocal processed_bytes, next_update
                for line in source:
                    processed_bytes += len(line.encode("utf-8"))
                    if processed_bytes >= next_update:
                        progress.update(processed_bytes)
                        next_update = processed_bytes + 64 * 1024
                    yield line

            reader = csv.reader(read_lines(), delimiter=delimiter)
            next(reader, None)
            row_count = sum(1 for _ in reader)
            progress.update(total_bytes)
            return row_count


class ProgressBar:
    _last_render_length = 0

    def __init__(self, label: str, total: int, width: int = 30) -> None:
        self.label = label
        self.total = total
        self.width = width
        self.processed = 0

    def __enter__(self) -> "ProgressBar":
        return self

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> None:
        self._render()
        sys.stdout.write("\n")
        sys.stdout.flush()
        ProgressBar._last_render_length = 0

    def update(self, processed: int) -> None:
        self.processed = processed
        self._render()

    def _render(self) -> None:
        ratio = 1 if self.total == 0 else min(self.processed / self.total, 1)
        filled = int(self.width * ratio)
        bar = "=" * filled
        if filled < self.width:
            bar += ">"
        bar += " " * (self.width - len(bar))
        percent = int(ratio * 100)
        output = (
            f"{self.label:<24} [{bar}] {percent:3d}% "
            f"{min(self.processed, self.total):,}/{self.total:,}"
        )
        padding = max(0, ProgressBar._last_render_length - len(output))
        sys.stdout.write(f"\r{output}{' ' * padding}")
        sys.stdout.flush()
        ProgressBar._last_render_length = len(output)


def print_count_table(title: str, rows: list[CountRow]) -> None:
    headers = ("File", "Rows")
    values = [(label, f"{count:,}") for label, count in rows]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in values))
        for index in range(len(headers))
    ]

    def border() -> str:
        return "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    def format_row(row: tuple[str, ...]) -> str:
        return "| " + " | ".join(
            value.ljust(widths[index]) for index, value in enumerate(row)
        ) + " |"

    print(title)
    print(border())
    print(format_row(headers))
    print(border())
    for row in values:
        print(format_row(row))
    print(border())
