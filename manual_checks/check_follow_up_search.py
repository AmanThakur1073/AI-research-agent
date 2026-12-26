from research_loop import (
    decide_follow_up,
    execute_follow_up_queries,
)


def main():
    decision = decide_follow_up(
        research_gaps=[
            "How does Agentic RAG affect retrieval latency?"
        ],
        verification_records=[],
        completed_queries=[],
        round_number=0,
        max_queries=1,
    )

    if not decision["continue_research"]:
        print("Research complete.")
        return

    print("Starting follow-up research...")

    evidence = execute_follow_up_queries(
        queries=decision["queries"],
        start_task_id=100,
        max_queries=1,
    )

    print("\n========== FOLLOW-UP RESULTS ==========")
    print("New evidence records:", len(evidence))

    for i, item in enumerate(evidence, 1):
        print(f"\nSource {i}")
        print("Title:", item["source_title"])
        print("URL:", item["url"])
        print("Content:", item["content"][:300])


if __name__ == "__main__":
    main()