import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import gapstate_benchmark
import vita_benchmark


class BrandCompatibilityTest(unittest.TestCase):
    def test_preferred_and_legacy_names_share_the_same_version(self):
        self.assertEqual(gapstate_benchmark.__version__, "1.0.2")
        self.assertEqual(gapstate_benchmark.__version__, vita_benchmark.__version__)

    def test_preferred_namespace_reexports_scorer(self):
        self.assertIs(gapstate_benchmark.score_rows, vita_benchmark.score_rows)


if __name__ == "__main__":
    unittest.main()
