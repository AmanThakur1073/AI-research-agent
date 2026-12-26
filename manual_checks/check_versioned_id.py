from source_verifier import extract_versioned_arxiv_id


def main():
    urls = [
        "https://arxiv.org/html/2603.07379v1",
        "https://arxiv.org/abs/2603.07379v2",
        "https://arxiv.org/pdf/2501.09136v3.pdf",
        "https://arxiv.org/abs/2501.09136",
    ]

    for url in urls:
        paper_id = extract_versioned_arxiv_id(url)
        print("URL:", url)
        print("Paper ID:", paper_id)
        print()


if __name__ == "__main__":
    main()