"""Run from the repo root: python -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from chrispytools.utils import EngNot


class UtilsTest(unittest.TestCase):
    def test_engineering_notation(self):
        self.assertEqual(EngNot(999999.0), "1M")
        self.assertEqual(EngNot(999.9999), "1k")
        self.assertEqual(EngNot(1500), "1.5k")
        self.assertEqual(EngNot(float("-inf")), "-inf")


if __name__ == "__main__":
    unittest.main()
