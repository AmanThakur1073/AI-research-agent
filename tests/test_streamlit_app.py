import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"


class StreamlitWorkflowTests(unittest.TestCase):
    def test_submit_preview_and_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.md"
            runs = []
            calls = []

            def fake_report(**kwargs):
                calls.append(kwargs["objective"])
                kwargs["progress"]("Analyzing evidence")
                text = "# Example report\n\nA supported finding."
                path.write_text(text, encoding="utf-8")
                runs.append({
                    "id": 1,
                    "objective": kwargs["objective"],
                    "created_at": "2026-12-26",
                    "report_path": str(path),
                })
                kwargs["on_report"](path, text)
                return 0

            report_module = types.ModuleType("run_research_report")
            report_module.main = fake_report
            memory_module = types.ModuleType("research_memory")
            memory_module.list_recent_runs = lambda: runs

            with patch.dict(sys.modules, {
                "run_research_report": report_module,
                "research_memory": memory_module,
            }):
                app = AppTest.from_file(str(APP)).run(timeout=20)
                self.assertFalse(app.exception)
                app.text_area[0].set_value("Compare example research methods")
                app.form_submit_button[0].click().run(timeout=20)
                self.assertFalse(app.exception)
                self.assertEqual(len(calls), 1)
                self.assertIn("Example report", app.session_state["latest_report"])
                self.assertEqual(len(app.selectbox), 1)
                self.assertTrue(app.get("download_button"))
                app.run(timeout=20)
                self.assertFalse(app.exception)
                self.assertEqual(len(calls), 1)

    def test_short_objective_does_not_start_research(self):
        def unexpected_report(**kwargs):
            self.fail("Research should not start for a short objective")

        report_module = types.ModuleType("run_research_report")
        report_module.main = unexpected_report
        memory_module = types.ModuleType("research_memory")
        memory_module.list_recent_runs = lambda: []
        with patch.dict(sys.modules, {
            "run_research_report": report_module,
            "research_memory": memory_module,
        }):
            app = AppTest.from_file(str(APP)).run(timeout=20)
            app.text_area[0].set_value("Short")
            app.form_submit_button[0].click().run(timeout=20)
            self.assertFalse(app.exception)
            self.assertTrue(app.error)


if __name__ == "__main__":
    unittest.main()
