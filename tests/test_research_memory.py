import tempfile
import unittest
from pathlib import Path

from research_memory import load_latest_run, save_run


class ResearchMemoryTests(unittest.TestCase):
    def test_save_and_load_latest(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "memory.sqlite3"
            result = {
                "objective": "Compare research methods",
                "evidence": [{"url": "https://arxiv.org/abs/2501.09136v3"}],
                "completed_queries": ["Compare methods"],
            }
            save_run(result, "report.md", db)
            loaded = load_latest_run("  compare  research methods ", db)
            self.assertEqual(loaded["evidence"], result["evidence"])
            self.assertEqual(loaded["report_path"], "report.md")
            self.assertIsNone(load_latest_run("Another objective", db))


if __name__ == "__main__":
    unittest.main()
