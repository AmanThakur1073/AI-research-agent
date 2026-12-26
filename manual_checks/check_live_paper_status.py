from source_verifier import (
    fetch_arxiv_metadata,
    check_status_indicators,
)


def main():
    arxiv_id = "2501.09136"

    print("Fetching paper metadata...")

    paper = fetch_arxiv_metadata(arxiv_id)

    print("\n========== PAPER DETAILS ==========")
    print("Title:", paper["title"])
    print("URL:", paper["url"])
    print("Updated:", paper["updated"])

    print("\nChecking status indicators...")

    result = check_status_indicators(paper)

    print("\n========== STATUS CHECK ==========")
    print("Status:", result["status"])

    if result["indicators"]:
        for indicator in result["indicators"]:
            print("-", indicator)
    else:
        print("No status indicators detected.")

    print("Manual verification required.")


if __name__ == "__main__":
    main()