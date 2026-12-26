from run_metrics import collect_metrics, save_metrics
from datetime import datetime
import sqlite3
from research_memory import load_latest_run, save_run
from pathlib import Path
from google.genai import errors
import httpx
from research_runner import run_research
from tools.web_search import SearchError
from finding_verifier import verify_finding_source
from report_generator import generate_report, merge_findings
from source_verifier import extract_arxiv_id, extract_versioned_arxiv_id


def _run_report(objective=None, max_rounds=1, reuse_evidence=False, progress=None, on_report=None):
    if objective is None:
        objective = (
            "Research Agentic RAG architectures "
            "and their latency trade-offs."
        )

    prior_run = None
    if reuse_evidence:
        try:
            prior_run = load_latest_run(objective)
            if prior_run is None:
                print("No saved evidence for this objective. Starting fresh.")
        except (sqlite3.Error, OSError, ValueError):
            print("Research memory could not be read. Starting fresh.")

    try:
        result = run_research(
            objective=objective,
            max_rounds=max_rounds,
            prior_run=prior_run,
            progress=progress,
        )
    except errors.APIError as error:
        if error.code not in (429, 500, 502, 503, 504):
            raise
        print("Gemini is temporarily unavailable. Research could not finish. Try again later.")
        return 1
    except httpx.TimeoutException:
        print("Gemini timed out. Research could not finish. Try again later.")
        return 1
    except SearchError as error:
        print(f"Initial search failed: {error}")
        return 1

    if result is None:
        print("Research could not produce an analysis.")
        return 1

    analysis = result["analysis"]

    evidence_by_url = {
        item["url"]: item for item in result["evidence"][:15]
    }

    def resolve_url(url):
        paper_id = extract_versioned_arxiv_id(url)
        if not paper_id:
            return None
        if "v" in paper_id:
            return url

        check = evidence_by_url[url].get("source_check", {})
        latest = check.get("latest") or {}
        latest_url = latest.get("url", "")
        latest_id = extract_versioned_arxiv_id(latest_url)

        if (
            check.get("decision") == "provisional"
            and latest.get("status") == "unknown"
            and latest_id
            and "v" in latest_id
            and extract_arxiv_id(latest_url) == paper_id
        ):
            return latest_url
        return None

    unique_findings = merge_findings(analysis.key_findings)

    records = []
    paper_cache = {}
    checked_findings = set()
    attempted_pairs = set()

    max_verifications = 5
    attempts = 0

    print("\n========== VERIFYING FINDINGS ==========")

    if progress:
        progress("Verifying findings")

    for index, finding in enumerate(unique_findings):
        for url in finding["source_urls"]:

            if attempts >= max_verifications:
                break

            if url not in evidence_by_url:
                continue

            verification_url = resolve_url(url)
            if verification_url is None:
                print(f"Finding {index + 1}: no versioned source available.")
                continue

            if verification_url != url:
                print(f"Finding {index + 1}: checking latest version {verification_url}")

            pair = (finding["claim"], verification_url)

            if pair in attempted_pairs:
                continue

            attempted_pairs.add(pair)
            attempts += 1

            try:
                record = verify_finding_source(
                    claim=finding["claim"],
                    source_url=verification_url,
                    paper_cache=paper_cache,
                )

                record["original_source_url"] = url
                records.append(record)
                checked_findings.add(index)

                print("Claim:", finding["claim"])
                print("Verdict:", record["verdict"])

            except errors.APIError as error:
                if error.code not in (429, 500, 502, 503, 504):
                    raise

                print("Gemini unavailable. Skipping this verification.")
            except httpx.TimeoutException:
                print(f"Finding {index + 1}: Gemini timed out.")
            except ValueError as error:
                known_reasons = {
                    "An explicit arXiv version is required.",
                    "Unsupported source URL.",
                    "Claim cannot be empty.",
                    "Gemini returned an empty response.",
                    "Evidence quote could not be verified.",
                    "Invalid arXiv paper ID.",
                    "Paper exceeds the size limit.",
                }
                reason = str(error)
                if reason not in known_reasons:
                    reason = "Validation failed; check the input and response format."
                print(f"Finding {index + 1}: verification skipped. {reason}")

            except OSError as error:
                code = getattr(error, "code", None)
                detail = f"HTTP {code}" if isinstance(code, int) else type(error).__name__
                print(f"Finding {index + 1}: retrieval failed ({detail}).")

        if attempts >= max_verifications:
            print("Verification limit reached.")
            break
    report = generate_report(objective, records)

    report += "\n\n## Remaining Research Gaps\n\n"

    if analysis.research_gaps:
        for gap in analysis.research_gaps:
            report += f"- {gap}\n"
    else:
        report += "No further gaps identified.\n"

    report += (
        "\n## Verification Coverage\n\n"
        f"- Findings generated: {len(analysis.key_findings)}\n"
        f"- Unique findings: {len(unique_findings)}\n"
        f"- Duplicate or empty findings removed: {len(analysis.key_findings) - len(unique_findings)}\n"
        f"- Unique findings checked: {len(checked_findings)}\n"
        f"- Completed source checks: {len(records)}\n"
        f"- Paper versions downloaded: {len(paper_cache)}\n"
    )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    path = Path(f"research_report_{timestamp}.md")

    with path.open("x", encoding="utf-8") as file:
        file.write(report)

    print("\nReport saved:", path)
    try:
        run_id = save_run(result, path)
        print("Research session saved:", run_id)
    except (sqlite3.Error, OSError, ValueError, TypeError):
        print("Report saved, but the research session could not be stored.")
    if on_report:
        on_report(path, report)
    return 0


def main(objective=None, max_rounds=1, reuse_evidence=False, progress=None, on_report=None):
    status = 1
    metrics = None
    try:
        with collect_metrics() as metrics:
            status = _run_report(objective, max_rounds, reuse_evidence, progress, on_report)
        return status
    finally:
        if metrics is not None:
            metrics["status"] = "completed" if status == 0 else "failed"
            try:
                path = save_metrics(metrics)
                print("Performance summary saved:", path)
            except OSError:
                print("Performance summary could not be saved.")


if __name__ == "__main__":
    main()