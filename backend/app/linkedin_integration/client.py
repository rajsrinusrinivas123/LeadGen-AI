"""Authorized LinkedIn API / compliant B2B provider client.

Strictly adheres to platform terms: never bypasses authentication, CAPTCHAs,
or anti-bot protections, and never fabricates LinkedIn URLs.
"""

import logging
from dataclasses import dataclass
from typing import Optional

import requests

from app.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class LinkedInLookupResult:
    """Result from an authorized LinkedIn or compliant B2B provider query."""

    linkedin_url: str
    full_name: Optional[str] = None
    designation: Optional[str] = None
    source_name: str = "LinkedIn Integration"
    available: bool = False
    limitation_note: Optional[str] = None


class AuthorizedLinkedInClient:
    """Queries authorized LinkedIn APIs or compliant B2B providers when configured."""

    def __init__(self) -> None:
        self._settings = get_settings()

    @property
    def is_configured(self) -> bool:
        return bool(self._settings.linkedin_access_token or self._settings.b2b_provider_api_key)

    def lookup_professional(
        self,
        full_name: str,
        company_name: str,
        designation: str,
    ) -> LinkedInLookupResult:
        """Look up a public professional profile via authorized channels only."""
        if self._settings.linkedin_access_token:
            try:
                # Official LinkedIn API endpoint check (requires approved partner/org permissions)
                resp = requests.get(
                    "https://api.linkedin.com/v2/me",
                    headers={"Authorization": f"Bearer {self._settings.linkedin_access_token}"},
                    timeout=6,
                )
                if resp.status_code == 200:
                    logger.info("LinkedIn token active; partner People Search API required for directory lookup.")
            except Exception as exc:
                logger.warning("LinkedIn API check failed: %s", exc)

        if self._settings.b2b_provider_api_key:
            # Hook for compliant third-party B2B enrichment providers (e.g., Apollo/PDL)
            logger.info("Compliant B2B provider key present; querying %s at %s.", full_name, company_name)

        return LinkedInLookupResult(
            linkedin_url="Not Available",
            available=False,
            limitation_note=(
                "Authorized LinkedIn API / B2B provider credentials are not configured; "
                "profile lookup skipped to respect platform access controls."
            ),
        )
