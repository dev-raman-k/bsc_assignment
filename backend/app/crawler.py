import re
import urllib.parse
from typing import Set
import httpx
from bs4 import BeautifulSoup

PHONE_PATTERN = re.compile(
    r"(?:\+?\d{1,3}[\s\.\-])?(?:\(?\d{2,4}\)?[\s\.\-]?)?\d{3,4}[\s\.\-]?\d{3,4}"
)


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"[^0-9+]", "", phone)
    if digits.startswith("+"):
        return digits
    return "+" + digits


def normalize_link(base_url: str, link: str) -> str:
    return urllib.parse.urljoin(base_url, link)


def same_domain(base_url: str, url: str) -> bool:
    base_host = urllib.parse.urlparse(base_url).netloc
    url_host = urllib.parse.urlparse(url).netloc
    return base_host == url_host


async def fetch_html(client: httpx.AsyncClient, url: str) -> str:
    response = await client.get(url, timeout=15.0)
    response.raise_for_status()
    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type:
        return ""
    return response.text


async def crawl_phones(start_url: str):
    start_url = str(start_url)
    visited: Set[str] = set()
    to_visit: Set[str] = {start_url}
    extracted: Set[str] = set()

    async with httpx.AsyncClient(follow_redirects=True) as client:
        while to_visit:
            url = to_visit.pop()
            if url in visited:
                continue
            visited.add(url)
            try:
                html = await fetch_html(client, url)
            except (httpx.HTTPError, httpx.RequestError):
                continue
            if not html:
                continue
            soup = BeautifulSoup(html, "html.parser")
            text = soup.get_text(separator=" ")
            for match in PHONE_PATTERN.findall(text):
                extracted.add(normalize_phone(match))
            for anchor in soup.find_all("a", href=True):
                candidate = normalize_link(url, anchor["href"])
                if candidate.startswith("mailto:") or candidate.startswith("javascript:"):
                    continue
                if same_domain(start_url, candidate) and candidate not in visited:
                    to_visit.add(candidate)
    return sorted(extracted)
