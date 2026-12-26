import argparse


def main():
    parser = argparse.ArgumentParser(
        description="Research a topic and generate a Markdown report."
    )
    parser.add_argument(
        "objective", nargs="*", help="Research objective in quotes"
    )
    parser.add_argument(
        "--max-rounds", type=int, default=1,
        help="Maximum follow-up rounds (default: 1)",
    )
    parser.add_argument(
        "--reuse-evidence", action="store_true",
        help="Reuse the latest saved evidence for the same objective.",
    )
    args = parser.parse_args()

    if args.max_rounds < 0:
        parser.error("--max-rounds must be zero or greater.")

    objective = " ".join(args.objective).strip()
    if not objective:
        try:
            objective = input("Research objective: ").strip()
        except EOFError:
            parser.error("Provide a research objective.")

    if not 15 <= len(objective) <= 2000:
        parser.error("The objective must contain 15 to 2000 characters.")

    from run_research_report import main as run_report
    return run_report(
        objective=objective,
        max_rounds=args.max_rounds,
        reuse_evidence=args.reuse_evidence,
    )


if __name__ == "__main__":
    raise SystemExit(main())
