import requests

def search_web(query: str, max_results: int = 3):
    """
    Safe web search (NO LLM, NO hallucination)
    Uses DuckDuckGo Instant Answer API
    """
    url = "https://api.duckduckgo.com/"
    params = {
        "q": query,
        "format": "json",
        "no_html": 1,
        "skip_disambig": 1
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
    except Exception:
        return []

    results = []

    if data.get("AbstractText"):
        results.append({
            "content": data["AbstractText"],
            "source": data.get("AbstractURL", "https://duckduckgo.com")
        })

    for topic in data.get("RelatedTopics", [])[:max_results]:
        if isinstance(topic, dict) and "Text" in topic:
            results.append({
                "content": topic["Text"],
                "source": topic.get("FirstURL", "https://duckduckgo.com")
            })

    return results
