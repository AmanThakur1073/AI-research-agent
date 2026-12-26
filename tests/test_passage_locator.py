import unittest

from passage_locator import find_relevant_passages, get_keywords


class PassageLocatorTests(unittest.TestCase):
    def test_ranks_relevant_passage_first(self):
        text = "Ocean waves carry energy across water. " * 8
        text += "Agentic retrieval uses planning and reflection."
        passages = find_relevant_passages(
            "Agentic retrieval uses planning and reflection",
            text,
            window_size=20,
            overlap=5,
            top_k=2,
        )
        self.assertTrue(passages)
        self.assertIn("planning", passages[0]["text"])
        self.assertEqual(passages[0]["score"], 1.0)

    def test_offsets_match_original_text(self):
        text = "Planning guides retrieval. Reflection improves planning."
        passages = find_relevant_passages(
            "planning reflection", text, window_size=4, overlap=2
        )
        for passage in passages:
            self.assertEqual(
                text[passage["start_char"]:passage["end_char"]],
                passage["text"],
            )

    def test_no_shared_keywords(self):
        self.assertEqual(
            find_relevant_passages("quantum optics", "Bananas grow quickly."),
            [],
        )

    def test_invalid_window_settings(self):
        with self.assertRaises(ValueError):
            find_relevant_passages("claim", "text", window_size=5, overlap=5)
        with self.assertRaises(ValueError):
            find_relevant_passages("claim", "text", top_k=0)

    def test_keyword_match_does_not_prove_support(self):
        passages = find_relevant_passages(
            "Planning improves retrieval",
            "Planning does not improve retrieval.",
        )
        self.assertTrue(passages)
        # Ranking uses exact words and does not evaluate meaning.
        self.assertGreater(passages[0]["score"], 0)


if __name__ == "__main__":
    unittest.main()
