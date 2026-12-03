import os
from typing import Any

from dotenv import load_dotenv
from tavily import TavilyClient

from utils.logger import log

load_dotenv()

_client: TavilyClient | None = None


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise ValueError(
                "TAVILY_API_KEY not found in environment variables."
            )
        _client = TavilyClient(api_key=api_key)
    return _client


def search_web(
    query: str,
    max_results: int = 5,
) -> list[dict[str, str]]:
    log("Tool", f"Searching: {query}")

    try:
        client = _get_client()
        response: dict[str, Any] = client.search(
            query=query,
            max_results=max_results,
        )
    except Exception as exc:
        log("Tool", f"Search failed for '{query}': {exc}")
        return []

    raw_results = response.get("results") or []
    notes: list[dict[str, str]] = []

    for item in raw_results:
        notes.append(
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "snippet": item.get("content", ""),
            }
        )

    log("Tool", f"Retrieved {len(notes)} results")
    return notes

from langchain_core.tools import tool

@tool
def tavily_search(query: str, max_results: int = 5) -> list[dict[str, str]]:
    """Search the web with Tavily for current research evidence and source URLs."""
    return search_web(query, max_results=max(1, min(max_results, 20)))
