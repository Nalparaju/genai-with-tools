from app.services.web_search import search_product_online
from app.models.schemas import ProductInfo


PRODUCT_PAGE_HINTS = [
    "products",
    "catalog",
    "devices",
    "equipment",
    "solutions",
]


async def discover_company_products_from_web(
    company_name: str,
    max_products: int = 10
) -> list[ProductInfo]:

    search_seed = f"{company_name} products catalog medical devices"
    findings = await search_product_online(search_seed)

    products = []

    for finding in findings:
        combined = f"{finding.title} {finding.source_url}".lower()

        if any(hint in combined for hint in PRODUCT_PAGE_HINTS):
            products.append(
                ProductInfo(
                    name=finding.title,
                    url=finding.source_url
                )
            )

    seen = set()
    unique_products = []

    for product in products:
        key = product.url or product.name

        if key in seen:
            continue

        seen.add(key)
        unique_products.append(product)

    return unique_products[:max_products]