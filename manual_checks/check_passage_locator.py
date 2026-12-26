from paper_reader import fetch_arxiv_text
from passage_locator import find_relevant_passages


def main():
    paper_id = "2501.09136v3"

    claim = (
        "Agentic RAG uses planning and reflection "
        "to dynamically refine retrieval."
    )

    print("Fetching paper...")
    text = fetch_arxiv_text(paper_id)

    print("\nFinding relevant passages...")

    passages = find_relevant_passages(
        claim=claim,
        paper_text=text,
        top_k=3,
    )

    print("\n========== PASSAGE RESULTS ==========")
    print("Claim:", claim)

    for i, passage in enumerate(passages, 1):
        print(f"\nPassage {i}")
        print("Keyword score:", round(passage["score"], 3))
        print("Keywords:", passage["matched_keywords"])
        print("Text:", passage["text"][:1000])


if __name__ == "__main__":
    main()