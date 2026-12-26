from paper_reader import fetch_arxiv_text
from passage_locator import find_relevant_passages
from claim_verifier import verify_claim


def main():
    claim = (
        "Agentic RAG uses planning and reflection "
        "to dynamically refine retrieval."
    )

    print("Fetching paper...")
    text = fetch_arxiv_text("2501.09136v3")

    print("Finding relevant passages...")
    passages = find_relevant_passages(
        claim=claim,
        paper_text=text,
        top_k=3,
    )

    print("Verifying claim...")
    result = verify_claim(claim, passages)

    print("\n========== CLAIM VERIFICATION ==========")
    print("Claim:", claim)
    print("Verdict:", result.verdict)
    print("Explanation:", result.explanation)
    print("Evidence quote:", result.evidence_quote)


if __name__ == "__main__":
    main()