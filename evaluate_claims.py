import json
from pathlib import Path
from datetime import datetime, timezone
import argparse
from collections import Counter

DATA = Path(__file__).resolve().parent / "evaluation" / "claim_cases.json"
LABELS = {"supported", "contradicted", "insufficient"}


def load_cases():
    cases = json.loads(DATA.read_text(encoding="utf-8"))
    ids = set()
    for case in cases:
        if (case["id"] in ids or case["expected"] not in LABELS
                or not case["claim"].strip() or not case["passages"]
                or any(not p["text"].strip() for p in case["passages"])):
            raise ValueError("Invalid or duplicate evaluation case.")
        ids.add(case["id"])
    if not cases:
        raise ValueError("No evaluation cases.")
    return cases


def main():
    parser = argparse.ArgumentParser(description="Evaluate claim verdicts.")
    parser.add_argument("--live", action="store_true",
                        help="Call Gemini for each example.")
    args = parser.parse_args()
    cases = load_cases()
    print(f"Loaded {len(cases)} labeled examples.")
    if not args.live:
        print("Dataset valid. Use --live to evaluate with Gemini.")
        return 0

    from claim_verifier import verify_claim

    results = []
    confusion = Counter()
    correct = 0
    errors = 0

    for case in cases:
        row = {"id": case["id"], "expected": case["expected"]}
        try:
            result = verify_claim(case["claim"], case["passages"])
            row["predicted"] = result.verdict
            row["correct"] = result.verdict == case["expected"]
            confusion[(case["expected"], result.verdict)] += 1
            correct += int(row["correct"])
            print(case["id"], "expected", case["expected"],
                  "got", result.verdict)
        except Exception as error:
            # Record the type without exposing request details or credentials.
            row["error"] = type(error).__name__
            errors += 1
            print(case["id"], "failed:", row["error"])
        results.append(row)

    completed = len(cases) - errors
    summary = {
        "total": len(cases),
        "completed": completed,
        "errors": errors,
        "correct": correct,
        "accuracy_completed": correct / completed if completed else None,
        "accuracy_all": correct / len(cases),
        "confusion": [
            {"expected": a, "predicted": b, "count": n}
            for (a, b), n in sorted(confusion.items())
        ],
        "results": results,
    }
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    output = DATA.parent / f"claim_results_{stamp}.json"
    with output.open("x", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"Correct: {correct}/{completed} completed; errors: {errors}")
    print(f"Accuracy across all cases: {summary['accuracy_all']:.1%}")
    print("Results saved:", output)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
