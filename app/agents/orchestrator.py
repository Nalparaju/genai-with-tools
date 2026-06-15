import asyncio

from app.models.schemas import MarketFinding
from app.agents.search_agents.tavily_agent import search_tavily
from app.agents.search_agents.ddg_agent import search_ddg
from app.agents.search_agents.serpapi_agent import search_serpapi
from app.agents.dedupe_agent import deduplicate_findings


def build_queries(product_name: str) -> list[str]:
    return [
        f'"{product_name}" for sale',
        f'"{product_name}" medical device',
        f'"{product_name}" refurbished',
        f'"{product_name}" surplus',
        f'"{product_name}" ebay',
        f'"{product_name}" dotmed',
        f'"{product_name}" westcmr',
        f'"{product_name}" revmed',
        f'"{product_name}" reddit',
        f'"{product_name}" hospital price transparency',
    ]


async def search_product_across_sources(product_name: str) -> list[MarketFinding]:
    queries = build_queries(product_name)

    tasks = []

    for query in queries:
        tasks.append(search_tavily(query, product_name))
        tasks.append(search_ddg(query, product_name))
        tasks.append(search_serpapi(query, product_name))

    results = await asyncio.gather(*tasks, return_exceptions=True)

    all_findings = []

    for result in results:
        if isinstance(result, Exception):
            print(f"Search agent failed: {result}")
            continue

        all_findings.extend(result)

    return deduplicate_findings(all_findings)