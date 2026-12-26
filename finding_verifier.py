from source_verifier import extract_versioned_arxiv_id
from paper_reader import fetch_arxiv_pages
from passage_locator import find_relevant_passages
from claim_verifier import verify_claim


def verify_finding_source(
    claim: str,
    source_url: str,
    paper_cache: dict | None = None,
) -> dict:
    paper_id = extract_versioned_arxiv_id(source_url)
    if not paper_id or "v" not in paper_id:
        raise ValueError("An explicit arXiv version is required.")

    if paper_cache is None:
        paper_cache = {}

    if paper_id not in paper_cache:
        print("Downloading:", paper_id)
        paper_cache[paper_id] = fetch_arxiv_pages(paper_id)
    else:
        print("Using cached paper:", paper_id)

    passages = []
    for page in paper_cache[paper_id]:
        for passage in find_relevant_passages(claim, page["text"], top_k=3):
            passages.append({
                **passage,
                "page": page["page"],
                "format": page["format"],
            })

    passages.sort(key=lambda p: p["score"], reverse=True)
    passages = passages[:3]
    result = verify_claim(claim, passages)

    quote = " ".join(result.evidence_quote.split())
    matching = next(
        (p for p in passages if quote and quote in " ".join(p["text"].split())),
        None,
    )

    assertions = []
    for assertion in result.assertions:
        item = assertion.model_dump()
        quote_text = " ".join(item["evidence_quote"].split())
        passage = next(
            (p for p in passages if quote_text and quote_text in " ".join(p["text"].split())),
            None,
        )
        item["page"] = passage["page"] if passage else None
        assertions.append(item)

    return {
        "source_url": source_url,
        "paper_id": paper_id,
        "claim": claim,
        "verdict": result.verdict,
        "explanation": result.explanation,
        "evidence_quote": result.evidence_quote,
        "assertions": assertions,
        "page": matching["page"] if matching else None,
        "format": matching["format"] if matching else None,
    }
