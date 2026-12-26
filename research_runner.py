import time

from planner import create_research_plan
from executor import execute_research_plan
from tools.web_search import SearchError
from source_verifier import (
    annotate_evidence,
    select_provisional_evidence,
    extract_arxiv_id,
)
from evidence_analyzer import analyze_evidence
from research_loop import (
    decide_follow_up,
    execute_follow_up_queries,
)


def source_identity(item):
    """Identify papers across different arXiv versions."""

    url = item["url"]
    return extract_arxiv_id(url) or url.strip().rstrip("/")


def run_research(objective: str, max_rounds: int = 1, prior_run=None, progress=None):
    if max_rounds < 0:
        raise ValueError("max_rounds cannot be negative.")

    def notify(stage):
        if progress:
            progress(stage)

    print("========== INITIAL RESEARCH ==========")
    notify("Starting research")

    if prior_run and prior_run.get("evidence"):
        print("Reusing evidence from the previous run; checking sources again.")
        evidence = [item.copy() for item in prior_run["evidence"]]
        completed_queries = list(prior_run.get("completed_queries", []))
        next_task_id = max((item.get("task_id", 0) for item in evidence), default=0) + 1
    else:
        notify("Planning research")
        plan = create_research_plan(objective)
        notify("Searching for evidence")
        evidence = execute_research_plan(
            plan=plan,
            max_results_per_task=3,
            task_limit=1,
        )
        completed_queries = [
            f"{task.title}. {task.description}"
            for task in plan.tasks[:1]
        ]
        next_task_id = max((task.task_id for task in plan.tasks), default=0) + 1

    if not evidence:
        print("No evidence collected.")
        return None

    notify("Checking source metadata")
    checked = annotate_evidence(
        evidence,
        max_checks=4,
    )

    selected = select_provisional_evidence(checked)
    for item in checked:
        check = item.get("source_check", {})
        print("URL:", item["url"])
        print("Decision:", check.get("decision"))
        print("Reason:", check.get("reason"))
        print("Latest:", check.get("latest"))
        print("Cited:", check.get("cited"))
        print()

    if not selected:
        print("No eligible evidence after source checks.")
        return None

    seen_sources = {
        source_identity(item)
        for item in evidence
    }

    print("\nAnalyzing initial evidence...")
    notify("Analyzing evidence")
    analysis = analyze_evidence(selected)

    for round_number in range(max_rounds):

        print(f"\n========== FOLLOW-UP ROUND {round_number + 1} ==========")

        decision = decide_follow_up(
            research_gaps=analysis.research_gaps,
            verification_records=[],
            completed_queries=completed_queries,
            round_number=round_number,
            max_rounds=max_rounds,
            max_queries=1,
        )

        if not decision["continue_research"]:
            print("Stopping:", decision["reason"])
            break

        notify(f"Running follow-up round {round_number + 1}")
        queries = decision["queries"]

        for query in queries:
            print("Follow-up query:", query)

        try:
            new_evidence = execute_follow_up_queries(
                queries=queries,
                start_task_id=next_task_id,
                max_queries=1,
            )
        except SearchError as error:
            print(f"Follow-up search failed: {error} Keeping current analysis.")
            break

        completed_queries.extend(queries)
        next_task_id += len(queries)

        unique_evidence = []

        for item in new_evidence:
            identity = source_identity(item)

            if identity not in seen_sources:
                seen_sources.add(identity)
                unique_evidence.append(item)

        if not unique_evidence:
            print("No new independent papers found.")
            break

        time.sleep(3)

        checked = annotate_evidence(
            unique_evidence,
            max_checks=4,
        )

        new_selected = select_provisional_evidence(checked)

        if not new_selected:
            print("No new eligible evidence.")
            break

        selected.extend(new_selected)

        print("Total eligible evidence:", len(selected))
        print("Updating analysis...")

        analysis = analyze_evidence(selected)

    print("\nResearch loop finished.")

    return {
        "objective": objective,
        "analysis": analysis,
        "evidence": selected,
        "completed_queries": completed_queries,
    }