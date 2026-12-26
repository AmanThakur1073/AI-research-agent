from finding_verifier import verify_finding_source


def main():
    claim = (
        "Agentic RAG uses planning and reflection "
        "to dynamically refine retrieval."
    )

    source_url = (
        "https://arxiv.org/html/2501.09136v3"
    )

    result = verify_finding_source(
        claim=claim,
        source_url=source_url,
    )

    print("\n========== FINDING VERIFICATION ==========")

    print("Claim:", result["claim"])
    print("Paper:", result["paper_id"])
    print("Source:", result["source_url"])
    print("Verdict:", result["verdict"])
    print("Explanation:", result["explanation"])
    print("Evidence:", result["evidence_quote"])


if __name__ == "__main__":
    main()