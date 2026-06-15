from app.services.web_search import search_product_online
from app.services.product_scraper import extract_products_from_url
from app.models.schemas import ProductInfo


PRODUCT_PAGE_HINTS = [
    "products",
    "catalog",
    "devices",
    "equipment",
    "solutions",
]


def looks_like_product_page(url: str, title: str) -> bool:
    combined = f"{url} {title}".lower()
    return any(hint in combined for hint in PRODUCT_PAGE_HINTS)


async def discover_company_products_from_web(
    company_name: str,
    max_products: int = 10
) -> list[ProductInfo]:

    search_seed = f"{company_name} products catalog medical devices"
    findings = await search_product_online(search_seed)

    candidate_urls = []

    for finding in findings:
        if looks_like_product_page(finding.source_url, finding.title):
            candidate_urls.append(finding.source_url)

    products = []

    for url in candidate_urls[:5]:
        try:
            scraped_products = await extract_products_from_url(
                url=url,
                max_products=max_products
            )
            products.extend(scraped_products)
        except Exception as e:
            print(f"Could not scrape {url}: {e}")

    return dedupe_products(products)[:max_products]


def dedupe_products(products: list[ProductInfo]) -> list[ProductInfo]:
    seen = set()
    unique = []

    for product in products:
        key = product.name.lower().strip()

        if not key:
            continue

        if key in seen:
            continue

        seen.add(key)
        unique.append(product)

    return unique