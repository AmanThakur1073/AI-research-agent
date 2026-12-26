from run_metrics import track_call
import re
from urllib.request import urlopen
from urllib.parse import urlencode
import xml.etree.ElementTree as ET
import time
from urllib.error import URLError
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit


def extract_arxiv_id(url: str) -> str | None:
    """Extract a modern arXiv paper ID without its version."""

    pattern = (
        r"^https?://(?:www\.)?arxiv\.org/"
        r"(?:abs|html|pdf)/"
        r"(\d{4}\.\d{4,5})"
        r"(?:v\d+)?(?:\.pdf)?/?(?:[?#].*)?$"
    )

    match = re.match(pattern, url.strip(), re.IGNORECASE)

    if match:
        return match.group(1)

    return None


def normalize_arxiv_url(url: str) -> str:
    """Return a common URL for an arXiv paper."""

    arxiv_id = extract_arxiv_id(url)

    if arxiv_id:
        return f"https://arxiv.org/abs/{arxiv_id}"

    return url.strip()




def fetch_arxiv_metadata(arxiv_id: str) -> dict:
    """Retrieve metadata for one arXiv paper."""

    params = urlencode({
        "id_list": arxiv_id,
        "max_results": 1
    })

    url = f"https://export.arxiv.org/api/query?{params}"

    with track_call("arxiv_metadata"), urlopen(url, timeout=30) as response:
        xml_data = response.read()

    root = ET.fromstring(xml_data)

    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "arxiv": "http://arxiv.org/schemas/atom"
    }

    entry = root.find("atom:entry", ns)

    if entry is None:
        raise ValueError("No matching paper found.")

    paper_url = entry.findtext("atom:id", "", ns)

    if "/abs/" not in paper_url:
        raise ValueError("arXiv returned an invalid paper entry.")

    title = entry.findtext("atom:title", "", ns)

    authors = [
        author.findtext("atom:name", "", ns)
        for author in entry.findall("atom:author", ns)
    ]

    return {
        "title": " ".join(title.split()),
        "authors": authors,
        "published": entry.findtext(
            "atom:published", "", ns
        ),
        "updated": entry.findtext(
            "atom:updated", "", ns
        ),
        "summary": entry.findtext(
            "atom:summary", "", ns
        ).strip(),
        "url": paper_url,
        "doi": entry.findtext(
            "arxiv:doi", "", ns
        ),
        "comment": entry.findtext(
            "arxiv:comment", "", ns
        )
    }
def check_status_indicators(paper: dict) -> dict:
    """Flag metadata that may require manual status review."""

    title = paper.get("title", "").lower()
    comment = paper.get("comment", "").lower()
    summary = paper.get("summary", "").lower()

    indicators = []

    withdrawal_phrases = (
        "this paper has been withdrawn",
        "this article has been withdrawn",
        "this submission has been withdrawn",
        "we withdraw this paper",
        "withdrawal notice",
    )

    correction_phrases = (
        "correction notice",
        "erratum",
        "corrigendum",
    )

    text = f"{title}\n{comment}\n{summary}"

    for phrase in withdrawal_phrases:
        if phrase in text:
            indicators.append(f"Possible withdrawal: {phrase}")

    for phrase in correction_phrases:
        if phrase in text:
            indicators.append(f"Possible correction: {phrase}")

    return {
        "status": "review_needed" if indicators else "unknown",
        "indicators": indicators,
    }




def annotate_evidence(evidence: list, max_checks: int = 4) -> list:
    """Attach version-aware source checks to evidence."""

    results = []
    cache = {}
    checks = 0

    def lookup(paper_id):
        nonlocal checks

        if paper_id in cache:
            return cache[paper_id]

        if checks >= max_checks:
            return {"status": "not_checked"}

        if checks > 0:
            time.sleep(3)

        checks += 1

        try:
            paper = fetch_arxiv_metadata(paper_id)
            returned_id = extract_versioned_arxiv_id(
                paper["url"]
            )

            if (
                not returned_id
                or extract_arxiv_id(paper["url"])
                != extract_arxiv_id(
                    f"https://arxiv.org/abs/{paper_id}"
                )
                or (
                    paper_id != returned_id
                    and paper_id != extract_arxiv_id(paper["url"])
                )
            ):
                result = {"status": "version_mismatch"}
            else:
                result = {
                    **check_status_indicators(paper),
                    "url": paper["url"],
                    "title": paper["title"],
                }

        except (URLError, TimeoutError, ValueError, ET.ParseError):
            result = {"status": "lookup_failed"}

        cache[paper_id] = result
        return result

    for item in evidence:
        record = item.copy()
        base_id = extract_arxiv_id(item["url"])
        cited_id = extract_versioned_arxiv_id(item["url"])

        if not base_id:
            record["source_check"] = {
                "decision": "hold",
                "reason": "unsupported",
            }
            results.append(record)
            continue

        latest = lookup(base_id)
        cited = lookup(cited_id)

        statuses = {
            latest["status"],
            cited["status"],
        }

        if "review_needed" in statuses:
            decision = "hold"
            reason = "Possible withdrawal or correction"
        elif statuses != {"unknown"}:
            decision = "hold"
            reason = "Metadata checks incomplete"
        else:
            decision = "provisional"
            reason = "No warning phrases detected"

        record["source_check"] = {
            "cited_id": cited_id,
            "cited": cited,
            "latest": latest,
            "decision": decision,
            "reason": reason,
        }

        results.append(record)

    return results


def extract_versioned_arxiv_id(url: str) -> str | None:
    """Extract an arXiv ID while preserving its version."""

    base_id = extract_arxiv_id(url)

    if not base_id:
        return None

    path = urlsplit(url.strip()).path
    match = re.search(r"(v\d+)(?:\.pdf)?/?$", path, re.I)

    version = match.group(1).lower() if match else ""

    return f"{base_id}{version}"

def select_provisional_evidence(evidence: list) -> list:
    """Select evidence eligible for preliminary analysis."""

    return [
        item
        for item in evidence
        if item.get("source_check", {}).get("decision")
        == "provisional"
    ]