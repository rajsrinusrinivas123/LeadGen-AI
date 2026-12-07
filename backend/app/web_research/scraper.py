"""Public company website & contact page extractor using Requests + BeautifulSoup4."""

import logging
import re
from dataclasses import dataclass, field
from typing import List, Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from app.config import get_settings
from app.web_research.robots import DomainRateLimiter, RobotsCompliance

logger = logging.getLogger(__name__)

_EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
_PHONE_PATTERN = re.compile(r"(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{2,5}\)?[\s\-]?)\d{3,5}[\s\-]?\d{3,5}")
_BLOCKED_EMAIL_PREFIXES = ("noreply@", "no-reply@", "donotreply@", "example@", "wixpress")


@dataclass
class ExtractedWebPage:
    """Structured information extracted from a public website."""

    url: str
    title: str = ""
    description: str = ""
    emails: List[str] = field(default_factory=list)
    phones: List[str] = field(default_factory=list)
    text_excerpt: str = ""
    contact_page_url: Optional[str] = None
    blocked_by_robots: bool = False


class PublicWebScraper:
    """Polite, robots-respecting scraper for public corporate websites."""

    def __init__(self) -> None:
        settings = get_settings()
        self._limiter = DomainRateLimiter(min_interval_seconds=settings.rate_limit_seconds)
        self._robots = RobotsCompliance()

    def _fetch_html(self, url: str, timeout: float = 8.0) -> Optional[str]:
        if not self._robots.is_allowed(url):
            logger.info("Skipping %s per robots.txt or platform restriction.", url)
            return None
        self._limiter.wait(url)
        try:
            resp = requests.get(
                url,
                headers={
                    "User-Agent": RobotsCompliance.USER_AGENT,
                    "Accept": "text/html,application/xhtml+xml",
                },
                timeout=timeout,
            )
            content_type = resp.headers.get("Content-Type", "").lower()
            if resp.status_code == 200 and ("text/html" in content_type or "text/plain" in content_type):
                return resp.text
        except Exception as exc:
            logger.debug("Failed fetching %s: %s", url, exc)
        return None

    def extract_company_page(self, url: str) -> ExtractedWebPage:
        """Fetch a public company URL and optionally its Contact/About page."""
        result = ExtractedWebPage(url=url)
        if not self._robots.is_allowed(url):
            result.blocked_by_robots = True
            return result

        html = self._fetch_html(url)
        if not html:
            return result

        soup = BeautifulSoup(html, "html.parser")
        if soup.title and soup.title.string:
            result.title = soup.title.string.strip()

        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc and meta_desc.get("content"):
            result.description = meta_desc["content"].strip()

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        visible_text = " ".join(soup.get_text(" ", strip=True).split())
        result.text_excerpt = visible_text[:2500]

        emails = set()
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            if href.lower().startswith("mailto:"):
                candidate = href[7:].split("?")[0].strip().lower()
                if candidate and not candidate.startswith(_BLOCKED_EMAIL_PREFIXES):
                    emails.add(candidate)

        for match in _EMAIL_PATTERN.findall(visible_text):
            low = match.lower()
            if not low.startswith(_BLOCKED_EMAIL_PREFIXES) and not low.endswith((".png", ".jpg", ".svg")):
                emails.add(low)

        phones = set()
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            if href.lower().startswith("tel:"):
                phones.add(href[4:].strip())

        for match in _PHONE_PATTERN.findall(visible_text):
            digits = re.sub(r"\D", "", match)
            if 8 <= len(digits) <= 15:
                phones.add(match.strip())

        # Check one contact page link on the same domain for public contact info
        base_host = urlparse(url).netloc.lower()
        for a in soup.find_all("a", href=True):
            text = (a.get_text() or "").lower()
            href = a["href"].strip()
            if any(k in text or k in href.lower() for k in ("contact", "about", "team", "leadership")):
                candidate_url = urljoin(url, href)
                if urlparse(candidate_url).netloc.lower() == base_host and candidate_url != url:
                    contact_html = self._fetch_html(candidate_url)
                    if contact_html:
                        result.contact_page_url = candidate_url
                        c_soup = BeautifulSoup(contact_html, "html.parser")
                        for t in c_soup(["script", "style", "noscript"]):
                            t.decompose()
                        c_text = " ".join(c_soup.get_text(" ", strip=True).split())
                        for m in _EMAIL_PATTERN.findall(c_text):
                            low = m.lower()
                            if not low.startswith(_BLOCKED_EMAIL_PREFIXES):
                                emails.add(low)
                        for m in _PHONE_PATTERN.findall(c_text):
                            digits = re.sub(r"\D", "", m)
                            if 8 <= len(digits) <= 15:
                                phones.add(m.strip())
                    break

        result.emails = sorted(emails)[:5]
        result.phones = sorted(phones)[:5]
        return result
