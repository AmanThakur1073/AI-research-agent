
from planner import create_research_plan
from executor import execute_research_plan


def main():
    objective = (
        "Research the latest developments in Agentic RAG, "
        "including architectures, retrieval techniques "
        "and evaluation methods."
    )

    print("Creating research plan...")

    plan = create_research_plan(objective)

    print("\nResearch plan created.")
    print("Total planned tasks:", len(plan.tasks))

    evidence = execute_research_plan(
        plan=plan,
        max_results_per_task=5,
        task_limit=2
    )

    print("\n========== FINAL EVIDENCE ==========")

    for i, item in enumerate(evidence, start=1):
        print(f"\nSOURCE {i}")
        print("Task:", item["task_title"])
        print("Title:", item["source_title"])
        print("URL:", item["url"])
        print("Content:", item["content"][:300])


if __name__ == "__main__":
    main()
