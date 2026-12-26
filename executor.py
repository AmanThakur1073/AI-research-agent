
from tools.web_search import search_web


def execute_research_task(task, max_results=5):
    """
    Searches the web for information related to one
    research task and returns structured evidence.
    """

    query = f"{task.title}. {task.description}"

    print(f"\nResearching Task {task.task_id}: {task.title}")

    search_results = search_web(
        query=query,
        max_results=max_results,
        search_depth="advanced",
        include_domains=[
            "arxiv.org",
            "aclanthology.org",
            "openreview.net"
        ]
    )

    evidence = []

    for result in search_results:
        evidence.append({
            "task_id": task.task_id,
            "task_title": task.title,
            "source_title": result["title"],
            "url": result["url"],
            "content": result["content"],
            "relevance_score": result["score"]
        })

    print(f"Collected {len(evidence)} sources.")

    return evidence


def execute_research_plan(plan, max_results_per_task=5, task_limit=2):
    """
    Executes multiple tasks from a research plan
    and combines their collected evidence.
    """

    all_evidence = []

    tasks = plan.tasks[:task_limit]

    print(f"\nStarting research execution for {len(tasks)} tasks.")

    for task in tasks:
        evidence = execute_research_task(
            task=task,
            max_results=max_results_per_task
        )

        all_evidence.extend(evidence)

    # Remove exact duplicate URLs
    unique_evidence = []
    seen_urls = set()

    for item in all_evidence:
        url = item["url"].strip().rstrip("/")

        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_evidence.append(item)

    print("\n========== EXECUTION SUMMARY ==========")
    print("Tasks processed:", len(tasks))
    print("Total results collected:", len(all_evidence))
    print("Unique URLs:", len(unique_evidence))

    return unique_evidence
