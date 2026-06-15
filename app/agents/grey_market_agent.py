from app.models.schemas import ProductDiscoveryResponse
from app.agents.product_discovery_agent import discover_products
from app.services.web_search import search_product_online
from app.agents.report_agent import generate_report
from app.agents.llm_report_agent import generate_llm_report


async def run_grey_market_agent(
    company_name: str,
    product_url: str | None = None,
    product_names: list[str] | None = None,
    catalog_pdf_url: str | None = None,
    image_url: str | None = None,
    max_products: int = 10,
) -> ProductDiscoveryResponse:

    products = await discover_products(
        company_name=company_name,
        product_url=product_url,
        product_names=product_names or [],
        catalog_pdf_url=catalog_pdf_url,
        image_url=image_url,
        max_products=max_products,
    )

    all_findings = []

    for product in products:
        findings = await search_product_online(product.name)
        all_findings.extend(findings)

    report = generate_report(all_findings)
    llm_report = await generate_llm_report(all_findings)

    summary = (
        f"Found {len(products)} products and "
        f"{len(all_findings)} public findings for {company_name}."
    )

    return ProductDiscoveryResponse(
        company_name=company_name,
        products=products,
        findings=all_findings,
        summary=summary,
        report=report,
        llm_report=llm_report,
    )