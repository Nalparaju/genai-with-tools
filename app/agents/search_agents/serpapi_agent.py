from serpapi import GoogleSearch

from app.core.config import settings
from app.models.schemas import MarketFinding
from app.agents.classifier_agent import classify_finding


async def search_serpapi(query: str, product_name: str) -> list[MarketFinding]:
    if not settings.serpapi_api_key:
        return []

    params = {
        "engine": "google",
        "q": query,
        "api_key": settings.serpapi_api_key,
        "num": 5,
    }

    search = GoogleSearch(params)
    response = search.get_dict()

    findings = []

    for result in response.get("organic_results", []):
        url = result.get("link", "")
        title = result.get("title", "")
        snippet = result.get("snippet", "")

        classification = classify_finding(url, title, snippet)

        findings.append(
            MarketFinding(
                product_name=product_name,
                source_url=url,
                title=title,
                snippet=snippet,
                risk_type=classification["risk_type"],
                source_type=classification["source_type"],
                confidence_score=classification["confidence_score"],
                search_provider="serpapi",
            )
        )

    return findings