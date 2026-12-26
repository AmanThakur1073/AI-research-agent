from urllib.error import HTTPError, URLError

from paper_reader import fetch_arxiv_text


def main():
    paper_id = "2501.09136v3"

    print("Fetching original paper:", paper_id)

    try:
        text = fetch_arxiv_text(paper_id)

        print("\n========== PAPER TEXT ==========")
        print("Characters:", len(text))
        print("\nPreview:")
        print(text[:1500])

    except HTTPError as error:
        print("HTTP error:", error.code)

        if error.code == 429:
            print("Rate limited. Wait before trying again.")

    except (URLError, TimeoutError, ValueError) as error:
        print("Paper retrieval failed:", error)


if __name__ == "__main__":
    main()