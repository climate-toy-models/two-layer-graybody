"""Checks for teaching content assembled by the Shiny app."""

import sys
import unittest
from pathlib import Path


PYTHON_SHINY_DIRECTORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PYTHON_SHINY_DIRECTORY))

from app import _preserve_display_math  # noqa: E402


class AppContentTests(unittest.TestCase):
    def test_display_math_is_one_uninterrupted_html_block(self) -> None:
        source = "Before\n\n$$\n\\begin{array}{cc}\na & b \\\\\nc & d\n\\end{array}\n$$\n\nAfter"
        rendered = _preserve_display_math(source)

        self.assertNotIn("$$", rendered)
        self.assertIn('<div class="math-display">\\[', rendered)
        display_block = rendered.split('<div class="math-display">', 1)[1].split(
            "</div>", 1
        )[0]
        self.assertNotIn("\n", display_block)
        self.assertIn(r"\begin{array}{cc}", display_block)


if __name__ == "__main__":
    unittest.main()
