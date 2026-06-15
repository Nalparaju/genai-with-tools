from app.agents.orchestrator import search_product_across_sources


async def search_product_online(product_name: str):
    return await search_product_across_sources(product_name)