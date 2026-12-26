import time
from urllib.error import HTTPError, URLError

from source_verifier import (
    fetch_arxiv_metadata,
    check_status_indicators,
)


def main():
    paper_ids = [
        "2603.07379v1",
        "2603.07379v2",
    ]

    for i, paper_id in enumerate(paper_ids):
        if i > 0:
            time.sleep(3)

        print(f"\nChecking {paper_id}...")

        try:
            paper = fetch_arxiv_metadata(paper_id)
            result = check_status_indicators(paper)

            print("Title:", paper["title"])
            print("Returned URL:", paper["url"])
            print("Status:", result["status"])
            print("Indicators:", result["indicators"])

        except HTTPError as error:
            if error.code == 429:
                print("Rate limit reached.")
                print(
                    "Retry-After:",
                    error.headers.get("Retry-After", "Not provided")
                )
                print("Stopping further requests.")
                return

            print("HTTP error:", error.code)
            return

        except (URLError, TimeoutError) as error:
            print("Connection failed:", error)
            return


if __name__ == "__main__":
    main()