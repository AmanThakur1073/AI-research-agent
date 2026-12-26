def decide_follow_up(
    research_gaps: list,
    verification_records: list,
    completed_queries: list,
    round_number: int,
    max_rounds: int = 2,
    max_queries: int = 3,
) -> dict:
    """Decide whether another research round is needed."""

    if round_number < 0 or max_rounds < 0 or max_queries < 1:
        raise ValueError("Invalid research limits.")

    if round_number >= max_rounds:
        return {
            "continue_research": False,
            "queries": [],
            "reason": "Maximum follow-up rounds reached.",
        }

    candidates = list(research_gaps)

    for record in verification_records:
        if record["verdict"] == "insufficient":
            candidates.append(
                f"Evidence supporting or refuting: {record['claim']}"
            )

        elif record["verdict"] == "contradicted":
            candidates.append(
                f"Independent studies examining: {record['claim']}"
            )

    seen = {
        " ".join(query.lower().split())
        for query in completed_queries
    }

    queries = []

    for candidate in candidates:
        query = candidate.strip()
        normalized = " ".join(query.lower().split())

        if normalized and normalized not in seen:
            queries.append(query)
            seen.add(normalized)

        if len(queries) >= max_queries:
            break

    return {
        "continue_research": bool(queries),
        "queries": queries,
        "reason": (
            "Follow-up questions remain."
            if queries
            else "No new follow-up queries available."
        ),
    }
def execute_follow_up_queries(
    queries: list,
    start_task_id: int,
    max_queries: int = 2,
) -> list:
    """Collect evidence for follow-up research questions."""

    from planner import ResearchTask
    from executor import execute_research_task

    if max_queries < 1:
        raise ValueError("max_queries must be positive.")

    evidence = []
    seen_urls = set()

    for i, query in enumerate(queries[:max_queries]):
        task = ResearchTask(
            task_id=start_task_id + i,
            title=query,
            description="Find research evidence answering this question.",
            expected_output="Relevant academic sources.",
        )

        results = execute_research_task(
            task=task,
            max_results=3,
        )

        for item in results:
            url = item["url"].strip().rstrip("/")

            if url and url not in seen_urls:
                seen_urls.add(url)
                evidence.append(item)

    return evidence