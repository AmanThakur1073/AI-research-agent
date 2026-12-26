from planner import create_research_plan
from executor import execute_research_plan
from source_verifier import annotate_evidence


def main():
    objective = (
        "Research Agentic RAG architectures "
        "and retrieval planning methods."
    )

    print("Creating research plan...")
    plan = create_research_plan(objective)

    evidence = execute_research_plan(
        plan=plan,
        max_results_per_task=2,
        task_limit=1,
    )

    if not evidence:
        print("No evidence collected.")
        return

    print("\nChecking sources...")
    checked = annotate_evidence(evidence, max_checks=2)

    print("\n========== SOURCE CHECK RESULTS ==========")

    for i, item in enumerate(checked, 1):
        check = item["source_check"]

        print(f"\nSource {i}")
        print("Title:", item["source_title"])
        print("URL:", item["url"])
        print("Status:", check["status"])

        if "paper_title" in check:
            print("Metadata title:", check["paper_title"])
            print("Metadata URL:", check["metadata_url"])
            print("Indicators:", check["indicators"])


if __name__ == "__main__":
    main()