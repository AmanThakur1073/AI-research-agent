from source_verifier import fetch_arxiv_metadata


def main():
    print("Fetching arXiv metadata...")

    paper = fetch_arxiv_metadata("2501.09136")

    print("\n========== PAPER METADATA ==========")

    print("Title:", paper["title"])
    print("Authors:", ", ".join(paper["authors"]))
    print("Published:", paper["published"])
    print("Updated:", paper["updated"])
    print("URL:", paper["url"])
    print("DOI:", paper["doi"] or "Not available")
    print("Comment:", paper["comment"] or "Not available")

    print("\nAbstract:")
    print(paper["summary"][:500])


if __name__ == "__main__":
    main()