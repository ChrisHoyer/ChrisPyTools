"""Run from the repo root: python -m unittest discover tests"""

import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from chrispytools.utils import EngNot, RevEngNot, printProgressBar


class UtilsTest(unittest.TestCase):
    def test_engineering_notation(self):
        self.assertEqual(EngNot(999999.0), "1M")
        self.assertEqual(EngNot(999.9999), "1k")
        self.assertEqual(EngNot(1500), "1.5k")
        self.assertEqual(EngNot(float("-inf")), "-inf")

    def test_reverse_notation(self):
        self.assertEqual(RevEngNot("1.5k"), 1500)
        with self.assertRaises(ValueError):
            RevEngNot("")

    def test_progress_bar_works_without_unicode(self):
        buffer = io.TextIOWrapper(io.BytesIO(), encoding="ascii")
        with contextlib.redirect_stdout(buffer):
            printProgressBar(1, 2, length=4)
            buffer.flush()
        self.assertIn(b"|##--|", buffer.buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
