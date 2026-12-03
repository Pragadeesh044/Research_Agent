from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("TAVILY_API_KEY")

if not api_key:
    raise ValueError(
        "TAVILY_API_KEY not found in environment variables."
    )

client = TavilyClient(
    api_key = api_key
)


def search_web(
    query: str,
    max_results: int = 5
):
    
    response = client.search(
        query=query,
        max_results=max_results
    )

    notes = []

    for result in response["results"]:

        notes.append(
            {
                "title": result["title"],
                "url": result["url"],
                "snippet": result["content"]
            }
        )

    return notes