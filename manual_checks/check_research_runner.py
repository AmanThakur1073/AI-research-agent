from research_runner import run_research


def main():
    objective = (
        "Research Agentic RAG architectures "
        "and their latency trade-offs."
    )

    result = run_research(
        objective=objective,
        max_rounds=1,
    )

    if result is None:
        print("Research could not produce an analysis.")
        return

    analysis = result["analysis"]

    print("\n========== FINAL ANALYSIS ==========")
    print("Summary:", analysis.topic_summary)

    print("\nFindings:", len(analysis.key_findings))
    print("Eligible sources:", len(result["evidence"]))

    print("\nRemaining research gaps:")

    for gap in analysis.research_gaps:
        print("-", gap)

    print("\nCompleted queries:")

    for query in result["completed_queries"]:
        print("-", query)


if __name__ == "__main__":
    main()