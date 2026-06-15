from ddgs import DDGS

from app.models.schemas import MarketFinding
from app.agents.classifier_agent import classify_finding


async def search_ddg(query: str, product_name: str) -> list[MarketFinding]:
    findings = []

    with DDGS() as ddgs:
        results = ddgs.text(query, max_results=5)

        for result in results:
            url = result.get("href", "")
            title = result.get("title", "")
            snippet = result.get("body", "")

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
                    search_provider="duckduckgo",
                )
            )

    return findings