def claim_key(claim: str) -> str:
    return " ".join(claim.casefold().split()).rstrip(".!?")


def merge_findings(findings):
    """Merge repeated claims while retaining every cited URL."""
    merged = {}
    for finding in findings:
        key = claim_key(finding.claim)
        if not key:
            continue
        if key not in merged:
            merged[key] = {"claim": finding.claim, "source_urls": []}
        urls = merged[key]["source_urls"]
        for url in finding.source_urls:
            if url not in urls:
                urls.append(url)
    return list(merged.values())


def generate_report(objective: str, records: list) -> str:
    """Generate a Markdown report from verification records."""

    lines = [
        "# Research Report",
        "",
        "## Research Objective",
        "",
        objective,
        "",
        "## Supported Findings",
        "",
    ]

    supported = [
        record for record in records
        if record["verdict"] == "supported"
    ]

    if not supported:
        lines.append("No findings received a supported verdict.")

    groups = {}
    for record in supported:
        groups.setdefault(claim_key(record["claim"]), []).append(record)

    for i, group in enumerate(groups.values(), 1):
        lines.extend([f"### Finding {i}", "", group[0]["claim"], ""])
        seen_sources = set()
        for record in group:
            source = record["paper_id"]
            if source in seen_sources:
                continue
            seen_sources.add(source)
            lines.extend([
                f"**Source** — [{source}](https://arxiv.org/abs/{source})",
                (f"**PDF page** — {record['page']}" if record.get("page") and not record.get("assertions") else ""),
                "",
                f"**Explanation** — {record['explanation']}",
                "",
            ])
            if record.get("assertions"):
                for assertion in record["assertions"]:
                    lines.extend([
                        f"**Assertion** — {assertion['assertion']}",
                        "",
                        f"> {assertion['evidence_quote']}",
                        (f"PDF page {assertion['page']}" if assertion.get("page") else ""),
                        "",
                    ])
            else:
                lines.extend([
                    "**Evidence passage**", "",
                    f"> {record['evidence_quote']}", "",
                ])

    lines.extend([
        "## Findings Requiring Review",
        "",
    ])

    review = [
        record for record in records
        if record["verdict"] != "supported"
    ]

    if not review:
        lines.append("No contradicted or insufficient verdicts recorded.")

    for record in review:
        lines.extend([
            f"- **{record['verdict']}** — {record['claim']}",
            f"  Source: {record['source_url']}",
        ])

    lines.extend([
        "",
        "## Limitations",
        "",
        "- Verdicts are model assessments of retrieved passages.",
        "- Different versions of one paper are not independent sources.",
        "- Findings without completed verification are not covered here.",
    ])

    return "\n".join(lines)