from research_loop import decide_follow_up


def main():
    result = decide_follow_up(
        research_gaps=[
            "How does Agentic RAG affect retrieval latency?",
            "What benchmarks evaluate Agentic RAG?",
        ],
        verification_records=[],
        completed_queries=[],
        round_number=0,
    )

    print("Continue:", result["continue_research"])
    print("Reason:", result["reason"])

    for query in result["queries"]:
        print("Query:", query)

    assert result["continue_research"] is True
    assert len(result["queries"]) == 2

    stopped = decide_follow_up(
        research_gaps=["Another research question"],
        verification_records=[],
        completed_queries=[],
        round_number=2,
        max_rounds=2,
    )

    assert stopped["continue_research"] is False

    print("\nStopping condition passed.")


if __name__ == "__main__":
    main()