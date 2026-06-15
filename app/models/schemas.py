from typing import Any
from pydantic import BaseModel


class ProductDiscoveryRequest(BaseModel):
    company_name: str
    product_url: str | None = None
    product_names: list[str] = []
    catalog_pdf_url: str | None = None
    image_url: str | None = None
    max_products: int = 10


class ProductInfo(BaseModel):
    name: str
    url: str | None = None


class MarketFinding(BaseModel):
    product_name: str
    source_url: str
    title: str
    snippet: str
    risk_type: str
    source_type: str = "unknown"
    confidence_score: float = 0.0
    search_provider: str = "unknown"


class ProductDiscoveryResponse(BaseModel):
    company_name: str
    products: list[ProductInfo]
    findings: list[MarketFinding]
    summary: str
    report: dict[str, Any] | None = None
    llm_report: str | None = None