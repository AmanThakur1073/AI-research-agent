from run_metrics import track_call
import re
from html.parser import HTMLParser
from urllib.request import urlopen, Request


class PaperTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "head"):
            self.skip = True

    def handle_endtag(self, tag):
        if tag in ("script", "style", "head"):
            self.skip = False

    def handle_data(self, data):
        if not self.skip:
            text = data.strip()

            if text:
                self.parts.append(text)

    def get_text(self):
        return " ".join(self.parts)


def fetch_arxiv_text(paper_id: str) -> str:
    """Retrieve text from an arXiv HTML paper."""

    if not re.fullmatch(r"\d{4}\.\d{4,5}(v\d+)?", paper_id):
        raise ValueError("Invalid arXiv paper ID.")

    url = f"https://arxiv.org/html/{paper_id}"

    request = Request(
        url,
        headers={"User-Agent": "ResearchAgent/1.0"}
    )

    with track_call("arxiv_html"), urlopen(request, timeout=30) as response:
        raw = response.read(5_000_001)

        if len(raw) > 5_000_000:
            raise ValueError("Paper exceeds the size limit.")

        html = raw.decode(
            response.headers.get_content_charset() or "utf-8",
            errors="replace",
        )

    parser = PaperTextParser()
    parser.feed(html)
    parser.close()

    return parser.get_text()

def extract_pdf_pages(pdf_bytes: bytes) -> list:
    """Extract text with one-based page numbers from a PDF."""
    import pymupdf

    if len(pdf_bytes) > 20_000_000:
        raise ValueError("PDF exceeds the size limit.")

    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
        if document.needs_pass:
            raise ValueError("PDF requires a password.")
        if len(document) > 300:
            raise ValueError("PDF exceeds the page limit.")

        pages = []
        for index, page in enumerate(document):
            text = page.get_text().strip()
            if text:
                pages.append({
                    "page": index + 1,
                    "text": " ".join(text.split()),
                    "format": "pdf",
                })

    if not pages:
        raise ValueError("PDF contains no extractable text.")
    return pages


def _fetch_arxiv_pdf(paper_id: str) -> list:
    request = Request(
        f"https://arxiv.org/pdf/{paper_id}",
        headers={"User-Agent": "ResearchAgent/1.0"},
    )
    with track_call("arxiv_pdf"), urlopen(request, timeout=30) as response:
        data = response.read(20_000_001)
    if len(data) > 20_000_000:
        raise ValueError("PDF exceeds the size limit.")
    if not data.lstrip().startswith(b"%PDF-"):
        raise ValueError("arXiv did not return a PDF.")
    return extract_pdf_pages(data)


def fetch_arxiv_pages(paper_id: str) -> list:
    """Read HTML first, falling back to PDF when HTML is unavailable."""
    from urllib.error import HTTPError

    if not re.fullmatch(r"\d{4}\.\d{4,5}(v\d+)?", paper_id):
        raise ValueError("Invalid arXiv paper ID.")

    try:
        text = fetch_arxiv_text(paper_id)
    except HTTPError as error:
        if error.code not in (404, 410):
            raise
    else:
        if text.strip():
            return [{"page": None, "text": text, "format": "html"}]

    return _fetch_arxiv_pdf(paper_id)
