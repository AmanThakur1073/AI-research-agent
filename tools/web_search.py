import os
from dotenv import load_dotenv
from tavily import TavilyClient
from tavily.errors import TimeoutError as TavilyTimeoutError
from api_retry import retry_call

class SearchError(RuntimeError):
    """Search could not complete."""


load_dotenv()

API_KEY = os.getenv("TAVILY_API_KEY")

if not API_KEY:
    raise ValueError("TAVILY_API_KEY is missing from .env")

client = TavilyClient(api_key=API_KEY)


def search_web(
    query: str,
    max_results: int = 5,
    search_depth: str = "advanced",
    include_domains: list = None
) -> list:
    """
    Search the internet using Tavily.

    Args:
        query: Search query.
        max_results: Maximum number of results.

    Returns:
        A list of structured search results.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not 1 <= max_results <= 10:
        raise ValueError("max_results must be between 1 and 10.")

    try:
        response = retry_call(
            lambda: client.search(
                query=query.strip(),
                search_depth=search_depth,
                max_results=max_results,
                include_domains=include_domains,
                include_answer=False,
            ),
            lambda error: isinstance(error, TavilyTimeoutError),
            provider="tavily",
        )

        results = []

        for item in response.get("results", []):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
                "score": item.get("score", 0.0)
            })

        return results

    except Exception as error:
        raise SearchError(
            f"Web search failed ({type(error).__name__})."
        ) from error
