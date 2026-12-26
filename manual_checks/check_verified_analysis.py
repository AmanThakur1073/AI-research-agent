from planner import create_research_plan
from executor import execute_research_plan
from source_verifier import (
    annotate_evidence,
    select_provisional_evidence,
)
from evidence_analyzer import analyze_evidence


def main():
    objective = (
        "Research Agentic RAG architectures "
        "and retrieval planning methods."
    )

    print("Creating research plan...")
    plan = create_research_plan(objective)

    print("\nCollecting evidence...")
    evidence = execute_research_plan(
        plan=plan,
        max_results_per_task=2,
        task_limit=1,
    )

    print("\nChecking sources...")
    checked = annotate_evidence(
        evidence,
        max_checks=4,
    )

    for item in checked:
        check = item["source_check"]
        print("\nSource:", item["source_title"])
        print("Decision:", check["decision"])
        print("Reason:", check["reason"])

    selected = select_provisional_evidence(checked)

    print("\n========== FILTER SUMMARY ==========")
    print("Total evidence:", len(evidence))
    print("Selected:", len(selected))
    print("Excluded:", len(checked) - len(selected))

    if not selected:
        print("No eligible evidence for analysis.")
        return

    print("\nAnalyzing selected evidence...")
    analysis = analyze_evidence(selected)

    # Validate citations against the analyzer's input limit
    valid_urls = {
        item["url"] for item in selected[:15]
    }

    for finding in analysis.key_findings:
        if not finding.source_urls:
            raise ValueError("Finding has no supporting URLs.")

        for url in finding.source_urls:
            if url not in valid_urls:
                raise ValueError(f"Unknown citation: {url}")

    print("\n========== RESEARCH ANALYSIS ==========")
    print("Summary:", analysis.topic_summary)

    for i, finding in enumerate(analysis.key_findings, 1):
        print(f"\nFinding {i}")
        print("Claim:", finding.claim)
        print("Confidence:", finding.confidence)
        print("Caveats:", finding.caveats)

        for url in finding.source_urls:
            print("Source:", url)

    print("\nContradictions:", analysis.contradictions)
    print("Research gaps:", analysis.research_gaps)
    print("Limitations:", analysis.overall_limitations)


if __name__ == "__main__":
    main()