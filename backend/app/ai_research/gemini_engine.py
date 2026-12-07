"""Google Gemini AI Research Engine with deterministic fallback.

Uses LLM strictly for query planning, public text extraction, company summarization,
and relevance reasoning—never as an authoritative source of fabricated contact info.
"""

import json
import logging
from typing import Any, Dict, List

from app.config import get_settings
from app.search_engine.schemas import SearchFilters

logger = logging.getLogger(__name__)


class AIResearchEngine:
    """Orchestrates Gemini-backed query planning and lead qualification summaries."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._client = None
        if self._settings.gemini_api_key:
            try:
                from google import genai  # type: ignore

                self._client = genai.Client(api_key=self._settings.gemini_api_key)
            except Exception as exc:
                logger.warning("Could not initialize Google GenAI client: %s", exc)
                self._client = None

    @property
    def is_gemini_active(self) -> bool:
        return self._client is not None

    def generate_search_queries(self, filters: SearchFilters) -> List[str]:
        """Generate targeted public web search queries from user filters."""
        loc = filters.resolved_location()
        roles = filters.target_roles or ["Founder", "CEO", "CTO", "Managing Director"]
        role_clause = " OR ".join(f'"{r}"' for r in roles[:4])

        base_queries = [
            f'"{filters.industry}" company "{loc}" ({role_clause}) contact',
            f'"{filters.industry}" "{loc}" "about us" OR "leadership" ({role_clause})',
            f'site:clutch.co OR site:crunchbase.com "{filters.industry}" "{loc}"',
        ]
        if filters.company_website:
            base_queries.insert(0, f'site:{filters.company_website} ({role_clause}) contact')

        if not self._client:
            return base_queries

        prompt = (
            "Generate 3 concise Google search queries to find official company websites and "
            "publicly documented leadership pages (never private scraping) matching:\n"
            f"- Industry: {filters.industry}\n"
            f"- Target Roles: {', '.join(roles)}\n"
            f"- Location: {loc}\n"
            f"- Company Size: {filters.company_size or 'Any'}\n"
            "Return ONLY a JSON array of 3 query strings."
        )
        try:
            response = self._client.models.generate_content(
                model=self._settings.gemini_model,
                contents=prompt,
            )
            text = (response.text or "").strip()
            start, end = text.find("["), text.rfind("]")
            if start != -1 and end != -1:
                parsed = json.loads(text[start : end + 1])
                if isinstance(parsed, list) and all(isinstance(x, str) for x in parsed):
                    return parsed[:4]
        except Exception as exc:
            logger.debug("Gemini query planning fallback triggered: %s", exc)

        return base_queries

    def evaluate_lead_relevance(
        self,
        lead: Dict[str, Any],
        filters: SearchFilters,
        score_result: Dict[str, Any],
    ) -> str:
        """Produce a transparent, concise AI explanation for why a lead matches or has gaps."""
        full_name = lead.get("full_name", "Unknown")
        designation = lead.get("designation", "Unknown Role")
        company_name = lead.get("company_name", "Unknown Company")
        industry = lead.get("industry", "Unknown Industry")
        location = lead.get("company_location", "Unknown Location")
        description = lead.get("company_description", "")
        email_status = lead.get("email_status", "Not Available")
        missing = score_result.get("missing_fields", [])

        if self._client:
            prompt = (
                "Write a concise 2-sentence B2B lead qualification summary.\n"
                "Rules: Do NOT invent contact details, and explicitly state that the score reflects "
                "profile fit and public data quality (not buyer intent).\n"
                f"Lead: {full_name}, {designation} at {company_name} ({industry}, {location}).\n"
                f"Company summary: {description}\n"
                f"Requested filters: Industry={filters.industry}, Roles={filters.target_roles}, "
                f"Location={filters.resolved_location()}.\n"
                f"Lead score: {score_result.get('total_score')}/100 ({score_result.get('lead_status')}).\n"
                f"Email status: {email_status}. Missing fields: {missing}."
            )
            try:
                response = self._client.models.generate_content(
                    model=self._settings.gemini_model,
                    contents=prompt,
                )
                text = (response.text or "").strip()
                if text:
                    return text
            except Exception as exc:
                logger.debug("Gemini lead evaluation fallback triggered: %s", exc)

        # Deterministic structured analysis fallback
        reasons = score_result.get("reasons", [])
        top_reason = reasons[0] if reasons else f"Aligned with {industry} in {location}."
        missing_note = (
            f" Missing/unverified fields: {', '.join(missing)}."
            if missing
            else " Core profile & business contact fields are populated."
        )
        return (
            f"{full_name} ({designation} at {company_name}) scored {score_result.get('total_score', 0)}/100 "
            f"({score_result.get('lead_status', 'Unscored')}). {top_reason}{missing_note} "
            "Note: Qualification reflects search-criteria fit and source quality, not expressed buyer interest."
        )
