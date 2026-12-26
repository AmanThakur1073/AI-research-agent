import unittest

from claim_checks import validate_assertions


class AssertionTests(unittest.TestCase):
    def setUp(self):
        self.passages = [{"text": "The method uses planning. Latency was 20 ms."}]

    def check(self, verdict, quote):
        return {
            "assertion": "Example assertion",
            "verdict": verdict,
            "evidence_quote": quote,
        }

    def test_all_supported(self):
        checks = [
            self.check("supported", "The method uses planning."),
            self.check("supported", "Latency was 20 ms."),
        ]
        self.assertEqual(validate_assertions(checks, self.passages), "supported")

    def test_partial_support_is_insufficient(self):
        checks = [
            self.check("supported", "The method uses planning."),
            self.check("insufficient", ""),
        ]
        self.assertEqual(validate_assertions(checks, self.passages), "insufficient")

    def test_contradiction_overrides_support(self):
        checks = [
            self.check("supported", "The method uses planning."),
            self.check("contradicted", "Latency was 20 ms."),
        ]
        self.assertEqual(validate_assertions(checks, self.passages), "contradicted")

    def test_invented_quote_rejected(self):
        with self.assertRaises(ValueError):
            validate_assertions(
                [self.check("supported", "Invented quotation")], self.passages
            )

    def test_empty_assertions_rejected(self):
        with self.assertRaises(ValueError):
            validate_assertions([], self.passages)


if __name__ == "__main__":
    unittest.main()
