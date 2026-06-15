from collections import defaultdict

from app.models.schemas import MarketFinding


def generate_report(findings: list[MarketFinding]):

    grouped = defaultdict(list)

    for finding in findings:
        grouped[finding.risk_type].append(finding)

    report = {
        "summary": {
            "total_findings": len(findings),
            "possible_resale": len(grouped["possible_resale"]),
            "marketplace": len(grouped["marketplace_listing"]),
            "forum": len(grouped["public_forum_discussion"]),
            "hospital": len(grouped["public_hospital_pricing_signal"]),
            "official": len(grouped["official_company_page"]),
        },
        "top_risks": grouped["possible_resale"][:10],
    }

    return report