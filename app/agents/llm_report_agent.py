from langchain_openai import ChatOpenAI

from app.core.config import settings
from app.models.schemas import MarketFinding


def format_findings(findings: list[MarketFinding], limit: int = 20) -> str:
    lines = []

    for finding in findings[:limit]:
        lines.append(
            f"""
Product: {finding.product_name}
Title: {finding.title}
URL: {finding.source_url}
Snippet: {finding.snippet}
Risk Type: {finding.risk_type}
Source Type: {finding.source_type}
Confidence: {finding.confidence_score}
"""
        )

    return "\n---\n".join(lines)


async def generate_llm_report(findings: list[MarketFinding]) -> str:
    if not settings.openai_api_key:
        return "LLM report skipped because OPENAI_API_KEY is missing."

    risky_findings = [
        finding for finding in findings
        if finding.risk_type in ["possible_resale", "marketplace_listing"]
    ]

    context = format_findings(risky_findings, limit=20)

    llm = ChatOpenAI(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
        temperature=0
    )

    prompt = f"""
You are a grey-market intelligence analyst for medical devices.

Analyze the public web findings below.

Rules:
- Use only the provided findings.
- Do not claim illegal activity.
- Say "possible grey-market signal" instead of definitive accusation.
- Focus on public marketplace, resale, refurbished, auction, distributor, and suspicious sales signals.
- Do not include patient-identifiable information.
- Return a concise business report.

Findings:
{context}

Return:
1. Executive Summary
2. High Priority Findings
3. Possible Reseller / Marketplace Signals
4. Recommended Next Actions
"""

    response = await llm.ainvoke(prompt)

    return response.content