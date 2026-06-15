import re
import httpx

from bs4 import BeautifulSoup
from urllib.parse import urljoin

from app.models.schemas import ProductInfo


PRODUCT_KEYWORDS = [
    "product",
    "products",
    "device",
    "system",
    "platform",
    "instrument",
    "generator",
    "access",
    "retrieval",
    "protector",
    "clip",
    "valve",
    "catheter",
    "implant",
]


BAD_TEXT = [
    "home",
    "careers",
    "contact",
    "privacy",
    "terms",
    "login",
    "search",
    "news",
    "education",
    "who we are",
]


async def extract_products_from_url(url: str, max_products: int = 10) -> list[ProductInfo]:
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        response = await client.get(url)
        response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    products = []

    # Strategy 1: known product cards
    products.extend(extract_from_product_cards(soup, url))

    # Strategy 2: product-looking links
    products.extend(extract_from_product_links(soup, url))

    # Strategy 3: headings
    products.extend(extract_from_headings(soup, url))

    return dedupe_products(products)[:max_products]


def extract_from_product_cards(soup: BeautifulSoup, base_url: str) -> list[ProductInfo]:
    products = []

    selectors = [
        "a.ImgContainer",
        "a.mobile--img-container",
        ".product a",
        ".products a",
        ".product-card a",
        ".card a",
    ]

    for selector in selectors:
        for element in soup.select(selector):
            href = element.get("href")
            text = clean_text(element.get_text(" ", strip=True))

            if is_good_product_text(text):
                products.append(
                    ProductInfo(
                        name=text,
                        url=urljoin(base_url, href) if href else base_url
                    )
                )

    return products


def extract_from_product_links(soup: BeautifulSoup, base_url: str) -> list[ProductInfo]:
    products = []

    for link in soup.find_all("a"):
        href = link.get("href")
        text = clean_text(link.get_text(" ", strip=True))

        if not href or not text:
            continue

        combined = f"{href} {text}".lower()

        if "/product" in combined or "/products" in combined:
            if is_good_product_text(text):
                products.append(
                    ProductInfo(
                        name=text,
                        url=urljoin(base_url, href)
                    )
                )

    return products


def extract_from_headings(soup: BeautifulSoup, base_url: str) -> list[ProductInfo]:
    products = []

    for tag in soup.find_all(["h1", "h2", "h3"]):
        text = clean_text(tag.get_text(" ", strip=True))

        if is_good_product_text(text):
            products.append(
                ProductInfo(
                    name=text,
                    url=base_url
                )
            )

    return products


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def is_good_product_text(text: str) -> bool:
    if not text:
        return False

    lower = text.lower()

    if len(text) < 4:
        return False

    if len(text) > 120:
        return False

    if lower in BAD_TEXT:
        return False

    if any(bad in lower for bad in BAD_TEXT):
        return False

    if any(keyword in lower for keyword in PRODUCT_KEYWORDS):
        return True

    # allow brand-like names with 2-5 words
    word_count = len(text.split())

    if 1 <= word_count <= 6 and text[0].isupper():
        return True

    return False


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