from planner import create_research_plan
from executor import execute_research_plan
from evidence_analyzer import analyze_evidence


def main():
    objective = (
        "Research Agentic RAG architectures "
        "and their evaluation methods."
    )

    print("Creating research plan...")
    plan = create_research_plan(objective)

    evidence = execute_research_plan(
        plan=plan,
        max_results_per_task=3,
        task_limit=1
    )

    if not evidence:
        print("No evidence collected.")
        return

    print("\nAnalyzing evidence...")
    analysis = analyze_evidence(evidence)

    # Check citations against the evidence sent to the analyzer
    valid_urls = {item["url"] for item in evidence[:15]}

    for finding in analysis.key_findings:
        if not finding.source_urls:
            raise ValueError("Finding has no supporting URLs.")

        for url in finding.source_urls:
            if url not in valid_urls:
                raise ValueError(f"Unknown citation: {url}")

    print("\n========== RESEARCH ANALYSIS ==========")
    print("\nSummary:", analysis.topic_summary)

    for i, finding in enumerate(analysis.key_findings, 1):
        print(f"\nFinding {i}")
        print("Claim:", finding.claim)
        print("Explanation:", finding.explanation)
        print("Confidence:", finding.confidence)
        print("Caveats:", finding.caveats)

        for url in finding.source_urls:
            print("Source:", url)

    print("\nContradictions:", analysis.contradictions)
    print("Research gaps:", analysis.research_gaps)
    print("Limitations:", analysis.overall_limitations)


if __name__ == "__main__":
    main()