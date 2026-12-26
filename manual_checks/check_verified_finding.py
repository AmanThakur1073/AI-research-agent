import time
from urllib.error import URLError
from datetime import datetime
from pathlib import Path

from report_generator import generate_report
from planner import create_research_plan
from executor import execute_research_plan
from source_verifier import (
    annotate_evidence,
    select_provisional_evidence,
)
from evidence_analyzer import analyze_evidence
from finding_verifier import verify_finding_source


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
    checked = annotate_evidence(evidence, max_checks=4)
    selected = select_provisional_evidence(checked)

    if not selected:
        print("No eligible evidence.")
        return

    print("\nAnalyzing evidence...")
    analysis = analyze_evidence(selected)

    valid_urls = {
        item["url"] for item in selected[:15]
    }

    attempts = 0
    records = []
    max_attempts = 2

    print("\n========== FINDING VERIFICATION ==========")

    for finding in analysis.key_findings:
        for url in finding.source_urls:

            if url not in valid_urls:
                print("Skipping unknown citation:", url)
                continue

            if attempts >= max_attempts:
                continue

            if attempts > 0:
                time.sleep(3)

            attempts += 1

            print("\nClaim:", finding.claim)
            print("Source:", url)

            try:
                result = verify_finding_source(
                    claim=finding.claim,
                    source_url=url,
                )
                records.append(result)

                print("Verdict:", result["verdict"])
                print("Explanation:", result["explanation"])
                print("Evidence:", result["evidence_quote"])

            except (URLError, TimeoutError, ValueError) as error:
                print("Verification unavailable:", type(error).__name__)

    report = generate_report(objective, records)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    report_path = Path(f"research_report_{timestamp}.md")

    with report_path.open("x", encoding="utf-8") as file:
        file.write(report)

    print("\nReport saved:", report_path)              


if __name__ == "__main__":
    main()