from tavily import TavilyClient

from app.core.config import settings
from app.models.schemas import MarketFinding
from app.agents.classifier_agent import classify_finding


async def search_tavily(query: str, product_name: str) -> list[MarketFinding]:
    if not settings.tavily_api_key:
        return []

    client = TavilyClient(api_key=settings.tavily_api_key)

    response = client.search(
        query=query,
        max_results=5,
        search_depth="basic"
    )

    findings = []

    for result in response.get("results", []):
        url = result.get("url", "")
        title = result.get("title", "")
        snippet = result.get("content", "")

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
                search_provider="tavily",
            )
        )

    return findings