import io
import unittest
from unittest.mock import patch

from scripts.console import ProgressBar


class ProgressBarTests(unittest.TestCase):
    def test_shorter_nested_bar_clears_previous_progress_text(self) -> None:
        output = io.StringIO()
        with patch("scripts.console.sys.stdout", output):
            with ProgressBar("Updating Books.csv", 250_679) as overall:
                overall.update(10_000)
                with ProgressBar("Open Library lookup", 9_997) as lookup:
                    lookup.update(300)

        rendered = output.getvalue()
        self.assertIn("300/9,997", rendered)
        self.assertNotIn("300/9,9970,679", rendered)


if __name__ == "__main__":
    unittest.main()
