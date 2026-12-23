import tempfile
import unittest
from pathlib import Path

from experiment.metrics import score


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "predictions.csv"

    def test_correct_predictions(self):
        self.path.write_text("prediction\n0\n1\n", encoding="utf-8")
        result = score(self.path, [0, 1])
        self.assertAlmostEqual(result["accuracy"], 1.0)
        self.assertAlmostEqual(result["f1_macro"], 1.0)

    def test_wrong_number_of_predictions(self):
        self.path.write_text("prediction\n0\n", encoding="utf-8")
        self.assertIn("error", score(self.path, [0, 1]))

    def test_wrong_column(self):
        self.path.write_text("label\n0\n1\n", encoding="utf-8")
        self.assertIn("error", score(self.path, [0, 1]))

    def test_empty_file(self):
        self.path.write_text("", encoding="utf-8")
        self.assertIn("error", score(self.path, [0, 1]))

    def test_missing_file(self):
        self.assertIn("error", score(self.path, [0, 1]))


if __name__ == "__main__":
    unittest.main()
