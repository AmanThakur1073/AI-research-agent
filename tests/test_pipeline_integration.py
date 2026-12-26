import contextlib
import importlib
import io
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


def load_workflow():
    config = types.ModuleType("config")
    config.client = None
    config.MODEL = "test-model"
    search = types.ModuleType("tools.web_search")
    search.search_web = lambda **kwargs: []
    search.SearchError = type("SearchError", (RuntimeError,), {})
    return patch.dict(sys.modules, {
        "config": config,
        "tools.web_search": search,
    })


class PipelineIntegrationTests(unittest.TestCase):
    def test_research_followup_and_report(self):
        with load_workflow():
            runner = importlib.import_module("research_runner")
            report = importlib.import_module("run_research_report")
            first = {
                "url": "https://arxiv.org/html/2501.09136v3",
                "source_title": "Example A",
                "content": "First excerpt",
                "relevance_score": 0.9,
                "source_check": {"decision": "provisional"},
            }
            second = {
                **first,
                "url": "https://arxiv.org/html/2601.07711v1",
                "source_title": "Example B",
            }
            plan = SimpleNamespace(tasks=[
                SimpleNamespace(task_id=1, title="Topic", description="Study topic")
            ])
            finding = SimpleNamespace(
                claim="Example claim", source_urls=[first["url"]]
            )
            initial = SimpleNamespace(
                key_findings=[finding], research_gaps=["Measure latency"]
            )
            final = SimpleNamespace(
                key_findings=[finding], research_gaps=[]
            )
            record = {
                "claim": finding.claim,
                "source_url": first["url"],
                "paper_id": "2501.09136v3",
                "verdict": "supported",
                "explanation": "Example explanation",
                "evidence_quote": "Example passage",
            }
            with (
                patch.object(runner, "create_research_plan", return_value=plan),
                patch.object(runner, "execute_research_plan", return_value=[first]),
                patch.object(runner, "annotate_evidence", side_effect=lambda items, **kw: items),
                patch.object(runner, "analyze_evidence", side_effect=[initial, final]) as analyze,
                patch.object(runner, "execute_follow_up_queries", return_value=[second]) as followup,
                patch.object(runner.time, "sleep"),
                patch.object(report, "verify_finding_source", return_value=record),
                tempfile.TemporaryDirectory() as tmp,
            ):
                previous = os.getcwd()
                try:
                    os.chdir(tmp)
                    with contextlib.redirect_stdout(io.StringIO()):
                        status = report.main("Compare example research methods", 1)
                    self.assertEqual(status, 0)
                    reports = list(Path(tmp).glob("research_report_*.md"))
                    self.assertEqual(len(reports), 1)
                    text = reports[0].read_text(encoding="utf-8")
                    self.assertIn("Example claim", text)
                    self.assertIn("Verification Coverage", text)
                    self.assertEqual(analyze.call_count, 2)
                    followup.assert_called_once()
                finally:
                    os.chdir(previous)

    def test_no_evidence_stops_before_analysis(self):
        with load_workflow():
            runner = importlib.import_module("research_runner")
            with (
                patch.object(runner, "create_research_plan", return_value=SimpleNamespace(tasks=[])),
                patch.object(runner, "execute_research_plan", return_value=[]),
                patch.object(runner, "analyze_evidence") as analyze,
                contextlib.redirect_stdout(io.StringIO()),
            ):
                result = runner.run_research("Research example methods", max_rounds=1)
                self.assertIsNone(result)
                analyze.assert_not_called()


if __name__ == "__main__":
    unittest.main()
