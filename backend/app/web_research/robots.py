"""Robots.txt compliance checker and per-domain request rate limiter."""

import logging
import threading
import time
from typing import Dict
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests

logger = logging.getLogger(__name__)


class DomainRateLimiter:
    """Enforce polite per-domain delay between HTTP requests."""

    def __init__(self, min_interval_seconds: float = 1.0) -> None:
        self._min_interval = max(0.2, min_interval_seconds)
        self._last_request: Dict[str, float] = {}
        self._lock = threading.Lock()

    def wait(self, url: str) -> None:
        domain = urlparse(url).netloc.lower()
        if not domain:
            return
        with self._lock:
            now = time.monotonic()
            last = self._last_request.get(domain)
            if last is not None:
                elapsed = now - last
                if elapsed < self._min_interval:
                    time.sleep(self._min_interval - elapsed)
            self._last_request[domain] = time.monotonic()


class RobotsCompliance:
    """Cache and evaluate robots.txt rules before scraping public pages."""

    USER_AGENT = "LeadGenAI-ResearchBot/1.0 (+https://leadgenai.example/responsible-crawling)"

    def __init__(self) -> None:
        self._parsers: Dict[str, RobotFileParser | None] = {}
        self._lock = threading.Lock()

    def is_allowed(self, url: str, timeout: float = 4.0) -> bool:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            return False

        # Never attempt automated scraping of restricted social platforms
        host = parsed.netloc.lower()
        if "linkedin.com" in host:
            return False

        origin = f"{parsed.scheme}://{parsed.netloc}"
        with self._lock:
            parser = self._parsers.get(origin)
            if origin not in self._parsers:
                parser = RobotFileParser()
                robots_url = f"{origin}/robots.txt"
                try:
                    resp = requests.get(
                        robots_url,
                        headers={"User-Agent": self.USER_AGENT},
                        timeout=timeout,
                    )
                    if resp.status_code == 200:
                        parser.parse(resp.text.splitlines())
                    else:
                        parser = None
                except Exception as exc:
                    logger.debug("Could not fetch robots.txt for %s: %s", origin, exc)
                    parser = None
                self._parsers[origin] = parser

        if parser is None:
            return True
        try:
            return parser.can_fetch(self.USER_AGENT, url)
        except Exception:
            return True
