import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import pymupdf

from paper_reader import extract_pdf_pages, fetch_arxiv_pages


class PDFReaderTests(unittest.TestCase):
    def test_extracts_text_and_page_numbers(self):
        with pymupdf.open() as doc:
            doc.new_page().insert_text((72, 72), "First page")
            doc.new_page().insert_text((72, 72), "Second page")
            data = doc.tobytes()
        pages = extract_pdf_pages(data)
        self.assertEqual([p["page"] for p in pages], [1, 2])
        self.assertIn("Second page", pages[1]["text"])
        self.assertEqual(pages[1]["format"], "pdf")

    def test_html_404_falls_back_to_pdf(self):
        error = HTTPError("https://arxiv.org/html/example", 404, "Not found", {}, None)
        with (
            patch("paper_reader.fetch_arxiv_text", side_effect=error),
            patch("paper_reader._fetch_arxiv_pdf", return_value=[{"page": 1, "text": "Example", "format": "pdf"}]) as pdf,
        ):
            pages = fetch_arxiv_pages("2501.09136v3")
        pdf.assert_called_once_with("2501.09136v3")
        self.assertEqual(pages[0]["page"], 1)

    def test_rate_limit_does_not_trigger_fallback(self):
        error = HTTPError("https://arxiv.org/html/example", 429, "Rate limited", {}, None)
        with (
            patch("paper_reader.fetch_arxiv_text", side_effect=error),
            patch("paper_reader._fetch_arxiv_pdf") as pdf,
        ):
            with self.assertRaises(HTTPError):
                fetch_arxiv_pages("2501.09136v3")
        pdf.assert_not_called()


if __name__ == "__main__":
    unittest.main()
