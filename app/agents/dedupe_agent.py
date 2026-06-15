from app.models.schemas import MarketFinding


def deduplicate_findings(findings: list[MarketFinding]) -> list[MarketFinding]:
    seen_urls = set()
    unique_findings = []

    for finding in findings:
        url = finding.source_url.lower().strip()

        if not url:
            continue

        if url in seen_urls:
            continue

        seen_urls.add(url)
        unique_findings.append(finding)

    return unique_findings