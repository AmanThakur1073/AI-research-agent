import unittest
from types import SimpleNamespace

from report_generator import merge_findings, generate_report


class FindingDeduplicationTests(unittest.TestCase):
    def test_merge_keeps_all_sources(self):
        findings = [
            SimpleNamespace(claim="Example claim.", source_urls=["a"]),
            SimpleNamespace(claim=" example  claim ", source_urls=["a", "b"]),
            SimpleNamespace(claim="Different claim", source_urls=["c"]),
        ]
        merged = merge_findings(findings)
        self.assertEqual(len(merged), 2)
        self.assertEqual(merged[0]["source_urls"], ["a", "b"])

    def test_report_groups_supported_sources(self):
        records = [
            {
                "claim": "Example claim.",
                "verdict": "supported",
                "paper_id": paper,
                "explanation": "Example",
                "evidence_quote": "Example text",
            }
            for paper in ("2501.09136v3", "2601.07711v1")
        ]
        report = generate_report("Example objective", records)
        self.assertEqual(report.count("### Finding "), 1)
        self.assertIn("2501.09136v3", report)
        self.assertIn("2601.07711v1", report)


if __name__ == "__main__":
    unittest.main()
