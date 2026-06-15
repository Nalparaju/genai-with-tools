from fastapi import FastAPI

from app.models.schemas import ProductDiscoveryRequest, ProductDiscoveryResponse
from app.agents.grey_market_agent import run_grey_market_agent

app = FastAPI(title="Grey Market Intelligence Agent")


@app.get("/")
def health_check():
    return {"status": "ok"}


@app.post("/agents/grey-market/discover", response_model=ProductDiscoveryResponse)
async def discover_grey_market(request: ProductDiscoveryRequest):
    result = await run_grey_market_agent(
        company_name=request.company_name,
        product_url=request.product_url,
        product_names=request.product_names,
        catalog_pdf_url=request.catalog_pdf_url,
        image_url=request.image_url,
        max_products=request.max_products,
    )

    return result