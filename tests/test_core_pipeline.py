import unittest
from unittest.mock import patch

from source_verifier import (
    annotate_evidence,
    extract_versioned_arxiv_id,
    select_provisional_evidence,
)
from research_loop import decide_follow_up
from report_generator import generate_report


class SourceTests(unittest.TestCase):
    def test_version_extraction(self):
        self.assertEqual(
            extract_versioned_arxiv_id(
                "https://arxiv.org/pdf/2501.09136v3.pdf"
            ),
            "2501.09136v3",
        )

    @patch("source_verifier.time.sleep")
    @patch("source_verifier.fetch_arxiv_metadata")
    def test_latest_withdrawal_holds_cited_version(self, fetch, sleep):
        def metadata(paper_id):
            latest = paper_id == "2603.07379"
            version = "v2" if latest else "v1"
            return {
                "title": "Example",
                "url": f"https://arxiv.org/abs/2603.07379{version}",
                "summary": (
                    "This submission has been withdrawn."
                    if latest else "An example abstract."
                ),
                "comment": "",
            }

        fetch.side_effect = metadata
        evidence = [{"url": "https://arxiv.org/html/2603.07379v1"}]
        checked = annotate_evidence(evidence, max_checks=2)
        self.assertEqual(checked[0]["source_check"]["decision"], "hold")
        self.assertEqual(select_provisional_evidence(checked), [])
        self.assertEqual(fetch.call_count, 2)

    def test_filter_excludes_unchecked(self):
        records = [
            {"source_check": {"decision": "provisional"}},
            {"source_check": {"decision": "hold"}},
            {},
        ]
        self.assertEqual(select_provisional_evidence(records), records[:1])


class LoopTests(unittest.TestCase):
    def test_round_limit(self):
        decision = decide_follow_up(
            ["A research gap"], [], [], round_number=2, max_rounds=2
        )
        self.assertFalse(decision["continue_research"])
        self.assertEqual(decision["queries"], [])

    def test_completed_queries_are_not_repeated(self):
        decision = decide_follow_up(
            ["Compare RAG", "Measure latency"],
            [],
            ["compare rag"],
            round_number=0,
        )
        self.assertEqual(decision["queries"], ["Measure latency"])


class ReportTests(unittest.TestCase):
    def test_supported_and_review_sections(self):
        records = [
            {
                "claim": "Example finding",
                "verdict": "supported",
                "explanation": "Example explanation",
                "paper_id": "2501.09136v3",
                "evidence_quote": "Example passage",
                "source_url": "https://arxiv.org/abs/2501.09136v3",
            },
            {
                "claim": "Uncertain finding",
                "verdict": "insufficient",
                "source_url": "https://arxiv.org/abs/2501.09136v3",
            },
        ]
        report = generate_report("Example objective", records)
        self.assertIn("Example finding", report)
        self.assertIn("Uncertain finding", report)
        self.assertIn("## Findings Requiring Review", report)


if __name__ == "__main__":
    unittest.main()
