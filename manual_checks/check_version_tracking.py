from unittest.mock import patch

from source_verifier import annotate_evidence


def fake_metadata(paper_id):
    version = (
        "v2"
        if paper_id == "2603.07379"
        else paper_id[-2:]
    )

    return {
        "title": "Example paper",
        "url": f"https://arxiv.org/abs/2603.07379{version}",
        "summary": (
            "This submission has been withdrawn."
            if version == "v2"
            else "Example research abstract."
        ),
        "comment": "",
    }


def main():
    evidence = [{
        "source_title": "Example paper",
        "url": "https://arxiv.org/html/2603.07379v1",
        "content": "Example search excerpt",
    }]

    with patch(
        "source_verifier.fetch_arxiv_metadata",
        side_effect=fake_metadata,
    ), patch("source_verifier.time.sleep"):

        checked = annotate_evidence(evidence)

    check = checked[0]["source_check"]

    print("Cited ID:", check["cited_id"])
    print("Cited status:", check["cited"]["status"])
    print("Latest status:", check["latest"]["status"])
    print("Decision:", check["decision"])
    print("Reason:", check["reason"])


if __name__ == "__main__":
    main()