from tools.web_search import search_web

results = search_web(
    query="Recent research papers on Agentic RAG",
    max_results=5,
    search_depth="advanced",
    include_domains=[
        "arxiv.org",
        "aclanthology.org",
        "openreview.net"
    ]
)

for i, result in enumerate(results, start=1):
    print(f"\nRESULT {i}")
    print("Title:", result["title"])
    print("URL:", result["url"])
    print("Content:", result["content"])