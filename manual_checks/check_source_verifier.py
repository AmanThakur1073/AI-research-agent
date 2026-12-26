from source_verifier import normalize_arxiv_url


def main():
    urls = [
        "https://arxiv.org/abs/2501.09136",
        "https://arxiv.org/html/2501.09136v2",
        "https://arxiv.org/pdf/2501.09136v3.pdf",
        "https://arxiv.org/html/2603.07379v1",
    ]

    print("========== SOURCE VERIFICATION ==========")

    for url in urls:
        print("\nOriginal:", url)
        print("Normalized:", normalize_arxiv_url(url))

    unique_papers = {
        normalize_arxiv_url(url)
        for url in urls
    }

    print("\nTotal URLs:", len(urls))
    print("Unique papers:", len(unique_papers))


if __name__ == "__main__":
    main()