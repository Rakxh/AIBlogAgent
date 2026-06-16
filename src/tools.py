import os
from tavily import TavilyClient

_client = None


def get_tavily_client():
    global _client
    if _client is None:
        _client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    return _client


def search_web(query, max_results=4):
    client = get_tavily_client()
    response = client.search(query=query, max_results=max_results)
    results = response.get("results", [])
    return [
        {
            "title": item.get("title"),
            "url": item.get("url"),
            "content": item.get("content"),
        }
        for item in results
    ]
