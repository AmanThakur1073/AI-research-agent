from source_verifier import select_provisional_evidence


def main():
    evidence = [
        {
            "source_title": "Paper A",
            "source_check": {"decision": "hold"},
        },
        {
            "source_title": "Paper B",
            "source_check": {"decision": "provisional"},
        },
        {
            "source_title": "Paper C",
        },
    ]

    selected = select_provisional_evidence(evidence)

    print("Total evidence:", len(evidence))
    print("Selected evidence:", len(selected))

    for item in selected:
        print("Selected:", item["source_title"])

    assert len(selected) == 1
    assert selected[0]["source_title"] == "Paper B"

    print("Filter test passed.")


if __name__ == "__main__":
    main()