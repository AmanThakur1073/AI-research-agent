from source_verifier import check_status_indicators


def main():
    examples = [
        {
            "title": "Agentic RAG Survey",
            "summary": "A survey of retrieval methods.",
            "comment": "",
        },
        {
            "title": "Example Research Paper",
            "summary": "This paper has been withdrawn.",
            "comment": "",
        },
        {
            "title": "Example Research Paper",
            "summary": "A study of retrieval methods.",
            "comment": "Correction notice added.",
        },
    ]

    for i, paper in enumerate(examples, 1):
        result = check_status_indicators(paper)

        print(f"\nExample {i}")
        print("Status:", result["status"])
        print("Indicators:", result["indicators"])


if __name__ == "__main__":
    main()