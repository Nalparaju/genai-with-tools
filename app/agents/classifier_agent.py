from urllib.parse import urlparse


OFFICIAL_DOMAINS = [
    "appliedmedical.com",
    "appliedmedical.eu",
]

MARKETPLACE_DOMAINS = [
    "ebay.",
    "dotmed.com",
    "westcmr.com",
    "revmedconnect.com",
    "medicalexpo.com",
    "bimedis.com",
    "machinio.com",
    "bidspotter.com",
]

RESELLER_KEYWORDS = [
    "for sale",
    "buy",
    "price",
    "$",
    "refurbished",
    "surplus",
    "used",
    "in stock",
    "add to cart",
    "request quote",
]

FORUM_DOMAINS = [
    "reddit.com",
]

HOSPITAL_KEYWORDS = [
    "hospital price transparency",
    "chargemaster",
    "cms.gov",
]


def get_domain(url: str) -> str:
    try:
        return urlparse(url).netloc.lower()
    except Exception:
        return ""


def is_bad_url(url: str) -> bool:
    if not url:
        return True

    if url.startswith("/goto") or url.startswith("/clev"):
        return True

    if not url.startswith("http"):
        return True

    return False


def classify_finding(url: str, title: str, snippet: str) -> dict:
    combined = f"{url} {title} {snippet}".lower()
    domain = get_domain(url)

    if is_bad_url(url):
        return {
            "risk_type": "invalid_result",
            "source_type": "invalid",
            "confidence_score": 0.0,
        }

    if any(official in domain for official in OFFICIAL_DOMAINS):
        return {
            "risk_type": "official_company_page",
            "source_type": "official",
            "confidence_score": 0.95,
        }

    if any(domain_key in domain for domain_key in MARKETPLACE_DOMAINS):
        return {
            "risk_type": "possible_resale",
            "source_type": "marketplace",
            "confidence_score": 0.9,
        }

    if any(forum in domain for forum in FORUM_DOMAINS):
        return {
            "risk_type": "public_forum_discussion",
            "source_type": "forum",
            "confidence_score": 0.8,
        }

    if any(keyword in combined for keyword in HOSPITAL_KEYWORDS):
        return {
            "risk_type": "public_hospital_pricing_signal",
            "source_type": "public_healthcare_data",
            "confidence_score": 0.75,
        }

    if any(keyword in combined for keyword in RESELLER_KEYWORDS):
        return {
            "risk_type": "possible_resale",
            "source_type": "reseller_or_distributor",
            "confidence_score": 0.65,
        }

    return {
        "risk_type": "unknown",
        "source_type": "unknown",
        "confidence_score": 0.2,
    }