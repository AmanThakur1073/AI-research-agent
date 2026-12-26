import json
import tempfile
import unittest

from run_metrics import collect_metrics, track_call, count_retry, save_metrics


class MetricsTests(unittest.TestCase):
    def test_counts_failures_and_retries(self):
        with collect_metrics() as metrics:
            try:
                with track_call("example"):
                    raise TimeoutError()
            except TimeoutError:
                count_retry("example")
            with track_call("example"):
                pass

        stats = metrics["services"]["example"]
        self.assertEqual(stats["attempts"], 2)
        self.assertEqual(stats["failures"], 1)
        self.assertEqual(stats["retries"], 1)
        self.assertGreaterEqual(metrics["duration_seconds"], 0)

    def test_saves_summary(self):
        with collect_metrics() as metrics:
            pass
        with tempfile.TemporaryDirectory() as tmp:
            path = save_metrics(metrics, tmp)
            self.assertEqual(json.loads(path.read_text())["services"], {})


if __name__ == "__main__":
    unittest.main()
