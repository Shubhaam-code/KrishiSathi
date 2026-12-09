"""unittest-compatible checks for shared model evaluation metrics."""
import unittest
from tests.benchmarks.benchmark_metrics import classification_metrics, regression_metrics

class BenchmarkMetricTests(unittest.TestCase):
    def test_classification_quality_metrics(self):
        result = classification_metrics([0, 1, 1, 0], [0, 1, 0, 0])
        self.assertAlmostEqual(result["accuracy"], 0.75)
        self.assertGreaterEqual(result["macro_f1"], 0.0)

    def test_yield_regression_metrics(self):
        result = regression_metrics([10, 20, 30], [11, 18, 33])
        self.assertAlmostEqual(result["mae"], 2.0)
        self.assertAlmostEqual(result["rmse"], (14 / 3) ** 0.5, places=5)

if __name__ == "__main__":
    unittest.main()
