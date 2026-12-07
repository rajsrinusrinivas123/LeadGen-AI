"""Asynchronous B2B lead discovery, verification, AI evaluation, and scoring pipeline."""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List

from app.ai_research.gemini_engine import AIResearchEngine
from app.company_extraction.normalizer import (
    clean_website_url,
    deduplicate_leads,
    detect_source_conflicts,
    normalize_text,
)
from app.config import get_settings
from app.contact_verification.verifier import ContactVerifier, aggregate_verification_status
from app.database.models import Company, Lead, LeadSource, Search
from app.database.session import SessionLocal
from app.lead_scoring.scorer import score_lead
from app.linkedin_integration.client import AuthorizedLinkedInClient
from app.sample_data import select_demo_candidates
from app.search_engine.schemas import SearchFilters
from app.web_research.scraper import PublicWebScraper
from app.web_research.search_provider import search_public_web

logger = logging.getLogger(__name__)


def _infer_country_code(location: str) -> str:
    low = (location or "").lower()
    if any(k in low for k in ("india", "bengaluru", "bangalore", "mumbai", "delhi", "pune", "hyderabad", "chennai")):
        return "IN"
    if any(k in low for k in ("uk", "london", "united kingdom")):
        return "GB"
    return "US"


def _update_search_progress(
    db: Any,
    search: Search,
    *,
    job_status: str,
    progress_percent: int,
    status_message: str,
    mode: str | None = None,
    error_message: str | None = None,
) -> None:
    search.job_status = job_status
    search.progress_percent = progress_percent
    search.status_message = status_message
    if mode is not None:
        search.mode = mode
    if error_message is not None:
        search.error_message = error_message
    if job_status in {"Completed", "Failed"}:
        search.completed_at = datetime.now(timezone.utc)
    db.commit()


def run_research_job(search_id: int, filters_dict: Dict[str, Any]) -> None:
    """Execute the multi-stage B2B lead discovery & qualification pipeline in the background."""
    db = SessionLocal()
    settings = get_settings()
    try:
        search = db.query(Search).filter(Search.id == search_id).first()
        if not search:
            return

        filters = SearchFilters(**filters_dict)
        target_location = filters.resolved_location()
        country_hint = _infer_country_code(target_location)

        ai_engine = AIResearchEngine()
        verifier = ContactVerifier()
        linkedin_client = AuthorizedLinkedInClient()
        scraper = PublicWebScraper()

        has_live_search = bool(settings.search_api_key and settings.search_engine_id)
        use_live = filters.research_mode == "live" or (filters.research_mode == "auto" and has_live_search)

        _update_search_progress(
            db,
            search,
            job_status="Running",
            progress_percent=15,
            status_message="Planning research queries with AI engine...",
            mode="live" if use_live else "demo",
        )

        queries = ai_engine.generate_search_queries(filters)
        candidates: List[Dict[str, Any]] = []
        actual_mode = "live" if use_live else "demo"

        if use_live and has_live_search:
            _update_search_progress(
                db,
                search,
                job_status="Running",
                progress_percent=35,
                status_message=f"Searching public web sources ({len(queries)} queries)...",
            )
            seen_urls: set[str] = set()
            for q in queries:
                for res in search_public_web(q, num_results=5):
                    if res.url in seen_urls or "linkedin.com" in res.url.lower():
                        continue
                    seen_urls.add(res.url)
                    page = scraper.extract_company_page(res.url)
                    if page.blocked_by_robots:
                        continue
                    domain_name = res.title.split("-")[0].split("|")[0].strip() or "Discovered Organization"
                    primary_email = page.emails[0] if page.emails else "Not Available"
                    primary_phone = page.phones[0] if page.phones else "Not Available"

                    # Attempt authorized LinkedIn lookup if credentials exist (otherwise honest Not Available)
                    li_res = linkedin_client.lookup_professional(
                        full_name="Leadership Contact",
                        company_name=domain_name,
                        designation=filters.target_roles[0] if filters.target_roles else "Executive",
                    )

                    candidates.append(
                        {
                            "full_name": f"Leadership Contact ({domain_name[:28]})",
                            "designation": filters.target_roles[0] if filters.target_roles else "Decision Maker",
                            "company_name": domain_name[:120],
                            "industry": filters.industry,
                            "company_description": page.description or res.snippet or "Public company page discovered via web search.",
                            "website": clean_website_url(res.url),
                            "company_location": target_location,
                            "employee_count": filters.company_size or filters.employee_count or "Not Available",
                            "company_type": filters.company_type or "Private",
                            "years_in_business": filters.years_in_business,
                            "email": primary_email,
                            "phone": primary_phone,
                            "linkedin_url": li_res.linkedin_url,
                            "is_demo": False,
                            "sources": [
                                {
                                    "source_type": res.source_provider,
                                    "source_name": res.title[:120] or "Web Search Result",
                                    "source_url": res.url,
                                    "extracted_fields": ["company_name", "website", "company_description"],
                                    "verification_status": "Unverified",
                                },
                                *(
                                    [
                                        {
                                            "source_type": "Official Contact Page",
                                            "source_name": "Public Website Contact Extraction",
                                            "source_url": page.contact_page_url or res.url,
                                            "extracted_fields": ["email", "phone"],
                                            "verification_status": "Unverified",
                                        }
                                    ]
                                    if (primary_email != "Not Available" or primary_phone != "Not Available")
                                    else []
                                ),
                            ],
                            "observations": [],
                        }
                    )

        if not candidates:
            if not settings.enable_demo_fallback and filters.research_mode == "live":
                _update_search_progress(
                    db,
                    search,
                    job_status="Completed",
                    progress_percent=100,
                    status_message="Live search returned 0 accessible leads (Demo fallback disabled).",
                    mode="live",
                )
                return

            actual_mode = "demo"
            _update_search_progress(
                db,
                search,
                job_status="Running",
                progress_percent=40,
                status_message=(
                    "Live Search API key not configured — loading clearly labeled Demo Mode sample records..."
                ),
                mode="demo",
            )
            demo_rows = select_demo_candidates(filters.industry, filters.target_roles, target_location)
            for row in demo_rows:
                item = dict(row)
                item["is_demo"] = True
                candidates.append(item)

        _update_search_progress(
            db,
            search,
            job_status="Running",
            progress_percent=60,
            status_message=f"Normalizing and deduplicating {len(candidates)} candidate records...",
            mode=actual_mode,
        )
        unique_candidates, dup_count = deduplicate_leads(candidates)

        _update_search_progress(
            db,
            search,
            job_status="Running",
            progress_percent=80,
            status_message="Verifying contacts, checking MX records, and running AI scoring...",
            mode=actual_mode,
        )

        saved_count = 0
        for cand in unique_candidates:
            email_val = normalize_text(cand.get("email"), "Not Available")
            phone_val = normalize_text(cand.get("phone"), "Not Available")
            linkedin_val = normalize_text(cand.get("linkedin_url"), "Not Available")
            website_val = clean_website_url(cand.get("website"))

            # Run real contact verification (never marks extracted contacts Verified without proof)
            email_res = verifier.verify_email(email_val, perform_dns=True)
            phone_res = verifier.verify_phone(phone_val, country_hint=country_hint)
            overall_verif = aggregate_verification_status(email_res.status, phone_res.status)

            # Optional post-extraction filters
            if filters.email_available and email_res.email == "Not Available":
                continue
            if filters.phone_available and phone_res.normalized_phone == "Not Available":
                continue
            if filters.linkedin_available and linkedin_val == "Not Available":
                continue
            if filters.verified_only and overall_verif not in {"Verified", "Deliverability Check Passed"}:
                continue

            sources_list = cand.get("sources", [])
            conflicts = detect_source_conflicts(cand, cand.get("observations", []))

            score_res = score_lead(
                lead_industry=cand.get("industry", filters.industry),
                target_industry=filters.industry,
                lead_designation=cand.get("designation", ""),
                target_roles=filters.target_roles,
                lead_location=cand.get("company_location", target_location),
                target_location=target_location,
                company_description=cand.get("company_description"),
                company_website=website_val,
                company_employee_count=cand.get("employee_count"),
                target_company_size=filters.company_size or filters.employee_count,
                email=email_res.email,
                email_status=email_res.status,
                phone=phone_res.normalized_phone,
                phone_status=phone_res.status,
                linkedin_url=linkedin_val,
                sources=sources_list,
            )

            if score_res["total_score"] < filters.min_lead_score:
                continue

            ai_summary = ai_engine.evaluate_lead_relevance(
                {
                    **cand,
                    "email_status": email_res.status,
                },
                filters,
                score_res,
            )

            # Reuse or create Company row
            company = (
                db.query(Company)
                .filter(
                    Company.company_name == cand["company_name"],
                    Company.location == cand.get("company_location"),
                )
                .first()
            )
            if not company:
                company = Company(
                    company_name=cand["company_name"],
                    industry=cand.get("industry", filters.industry),
                    description=cand.get("company_description"),
                    website=website_val,
                    location=cand.get("company_location", target_location),
                    employee_count=cand.get("employee_count"),
                    company_type=cand.get("company_type"),
                    years_in_business=cand.get("years_in_business"),
                )
                db.add(company)
                db.flush()

            lead = Lead(
                user_id=search.user_id,
                search_id=search.id,
                company_id=company.id,
                full_name=cand["full_name"],
                designation=cand["designation"],
                email=email_res.email,
                phone=phone_res.normalized_phone,
                linkedin_url=linkedin_val,
                email_status=email_res.status,
                phone_status=phone_res.status,
                lead_score=score_res["total_score"],
                lead_status=score_res["lead_status"],
                verification_status=overall_verif,
                score_breakdown=score_res,
                ai_summary=ai_summary,
                missing_fields=score_res["missing_fields"],
                conflict_flags=conflicts,
                is_demo=bool(cand.get("is_demo", False)),
            )
            db.add(lead)
            db.flush()

            for src in sources_list:
                src_status = src.get("verification_status", "Unverified")
                if "email" in src.get("extracted_fields", []) and email_res.status != "Not Available":
                    src_status = email_res.status
                db.add(
                    LeadSource(
                        lead_id=lead.id,
                        source_type=src.get("source_type", "Public Web Source"),
                        source_name=src.get("source_name", "Public Web Source"),
                        source_url=src.get("source_url", website_val),
                        extracted_fields=src.get("extracted_fields", []),
                        verification_status=src_status,
                    )
                )
            saved_count += 1

        mode_label = "Demo Mode (labeled sample records)" if actual_mode == "demo" else "Live Public Research"
        _update_search_progress(
            db,
            search,
            job_status="Completed",
            progress_percent=100,
            status_message=(
                f"Completed via {mode_label}: {saved_count} qualified leads saved"
                + (f" ({dup_count} duplicates filtered)." if dup_count else ".")
            ),
            mode=actual_mode,
        )
    except Exception as exc:
        logger.exception("Research job %s failed", search_id)
        search = db.query(Search).filter(Search.id == search_id).first()
        if search:
            _update_search_progress(
                db,
                search,
                job_status="Failed",
                progress_percent=100,
                status_message="Research job encountered an error.",
                error_message=str(exc),
            )
    finally:
        db.close()
