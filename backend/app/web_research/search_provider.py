"""Public web search integrations (Google Programmable Search Engine)."""

import logging
from dataclasses import dataclass
from typing import List

import requests

from app.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class SearchResultItem:
    """Normalized search result item with provenance."""

    title: str
    url: str
    snippet: str
    source_provider: str


def search_public_web(query: str, num_results: int = 8) -> List[SearchResultItem]:
    """Query Google Programmable Search Engine when API credentials are configured."""
    settings = get_settings()
    if not settings.search_api_key or not settings.search_engine_id:
        return []

    endpoint = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": settings.search_api_key,
        "cx": settings.search_engine_id,
        "q": query,
        "num": min(max(num_results, 1), 10),
    }

    try:
        resp = requests.get(endpoint, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        items = data.get("items", []) or []
        results: List[SearchResultItem] = []
        for item in items:
            link = (item.get("link") or "").strip()
            if not link:
                continue
            results.append(
                SearchResultItem(
                    title=(item.get("title") or "").strip(),
                    url=link,
                    snippet=(item.get("snippet") or "").strip(),
                    source_provider="Google Programmable Search",
                )
            )
        return results
    except Exception as exc:
        logger.warning("Google Programmable Search request failed: %s", exc)
        return []
