"""Leads discovery, retrieval, verification, scoring, saving, export, and analytics APIs."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session, joinedload

from app.authentication.dependencies import get_current_user
from app.config import get_settings
from app.contact_verification.verifier import ContactVerifier, aggregate_verification_status
from app.database.models import Company, Lead, SavedLead, Search, User
from app.database.session import get_db
from app.export.exporter import export_leads_to_csv, export_leads_to_excel
from app.lead_scoring.scorer import score_lead
from app.pipeline import run_research_job
from app.search_engine.schemas import (
    LeadOut,
    SaveLeadRequest,
    ScoreLeadRequest,
    SearchCreateResponse,
    SearchFilters,
    VerifyLeadRequest,
)

leads_router = APIRouter(tags=["Leads & Export"])


def _serialize_lead(lead: Lead, saved_ids: set[int]) -> LeadOut:
    return LeadOut(
        id=lead.id,
        search_id=lead.search_id,
        full_name=lead.full_name,
        designation=lead.designation,
        email=lead.email,
        phone=lead.phone,
        linkedin_url=lead.linkedin_url,
        email_status=lead.email_status,
        phone_status=lead.phone_status,
        lead_score=lead.lead_score,
        lead_status=lead.lead_status,
        verification_status=lead.verification_status,
        score_breakdown=lead.score_breakdown or {},
        ai_summary=lead.ai_summary,
        missing_fields=lead.missing_fields or [],
        conflict_flags=lead.conflict_flags or [],
        is_demo=bool(lead.is_demo),
        is_saved=lead.id in saved_ids,
        created_at=lead.created_at,
        company=lead.company,
        sources=lead.sources,
    )


@leads_router.post("/api/leads/discover", response_model=SearchCreateResponse, status_code=202)
def discover_leads(
    payload: SearchFilters,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SearchCreateResponse:
    """Trigger an asynchronous B2B lead discovery job (convenience alias for /api/search/create)."""
    settings = get_settings()
    has_live_keys = bool(settings.search_api_key and settings.search_engine_id)
    initial_mode = (
        "live"
        if (payload.research_mode == "live" or (payload.research_mode == "auto" and has_live_keys))
        else "demo"
    )

    search = Search(
        user_id=current_user.id,
        industry=payload.industry.strip(),
        target_roles=[r.strip() for r in payload.target_roles if r.strip()],
        location=payload.resolved_location(),
        company_size=payload.company_size or payload.employee_count,
        filters=payload.model_dump(),
        job_status="Pending",
        progress_percent=5,
        status_message="Queued for lead discovery & verification...",
        mode=initial_mode,
    )
    db.add(search)
    db.commit()
    db.refresh(search)

    background_tasks.add_task(run_research_job, search.id, payload.model_dump())
    return SearchCreateResponse(
        search_id=search.id,
        job_status=search.job_status,
        progress_percent=search.progress_percent,
        status_message=search.status_message or "Queued",
        mode=search.mode,
        created_at=search.created_at,
    )


def _query_filtered_leads(
    db: Session,
    user_id: int,
    *,
    search_id: Optional[int] = None,
    q: Optional[str] = None,
    industry: Optional[str] = None,
    designation: Optional[str] = None,
    location: Optional[str] = None,
    verified_only: bool = False,
    saved_only: bool = False,
    min_score: int = 0,
    sort_by: str = "score_desc",
    lead_ids: Optional[List[int]] = None,
) -> tuple[List[Lead], set[int]]:
    saved_rows = db.query(SavedLead.lead_id).filter(SavedLead.user_id == user_id).all()
    saved_ids = {r[0] for r in saved_rows}

    query = (
        db.query(Lead)
        .join(Company, Lead.company_id == Company.id)
        .options(joinedload(Lead.company), joinedload(Lead.sources))
        .filter(Lead.user_id == user_id)
    )

    if search_id is not None:
        query = query.filter(Lead.search_id == search_id)
    if lead_ids:
        query = query.filter(Lead.id.in_(lead_ids))
    if q and q.strip():
        pattern = f"%{q.strip()}%"
        query = query.filter(
            (Lead.full_name.ilike(pattern))
            | (Company.company_name.ilike(pattern))
            | (Lead.designation.ilike(pattern))
        )
    if industry and industry.strip():
        query = query.filter(Company.industry.ilike(f"%{industry.strip()}%"))
    if designation and designation.strip():
        query = query.filter(Lead.designation.ilike(f"%{designation.strip()}%"))
    if location and location.strip():
        query = query.filter(Company.location.ilike(f"%{location.strip()}%"))
    if verified_only:
        query = query.filter(Lead.verification_status.in_(["Verified", "Deliverability Check Passed"]))
    if min_score > 0:
        query = query.filter(Lead.lead_score >= min_score)
    if saved_only:
        if not saved_ids:
            return [], saved_ids
        query = query.filter(Lead.id.in_(saved_ids))

    if sort_by == "score_asc":
        query = query.order_by(Lead.lead_score.asc(), Lead.created_at.desc())
    elif sort_by == "newest":
        query = query.order_by(Lead.created_at.desc())
    else:
        query = query.order_by(Lead.lead_score.desc(), Lead.created_at.desc())

    return query.all(), saved_ids


@leads_router.get("/api/leads", response_model=List[LeadOut])
def list_leads(
    search_id: Optional[int] = Query(default=None),
    q: Optional[str] = Query(default=None),
    industry: Optional[str] = Query(default=None),
    designation: Optional[str] = Query(default=None),
    location: Optional[str] = Query(default=None),
    verified_only: bool = Query(default=False),
    saved_only: bool = Query(default=False),
    min_score: int = Query(default=0, ge=0, le=100),
    sort_by: str = Query(default="score_desc"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[LeadOut]:
    """List and filter leads belonging to the current user."""
    leads, saved_ids = _query_filtered_leads(
        db,
        current_user.id,
        search_id=search_id,
        q=q,
        industry=industry,
        designation=designation,
        location=location,
        verified_only=verified_only,
        saved_only=saved_only,
        min_score=min_score,
        sort_by=sort_by,
    )
    return [_serialize_lead(lead, saved_ids) for lead in leads]


@leads_router.get("/api/leads/{lead_id}", response_model=LeadOut)
def get_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> LeadOut:
    """Fetch complete lead profile with source evidence and scoring details."""
    lead = (
        db.query(Lead)
        .options(joinedload(Lead.company), joinedload(Lead.sources))
        .filter(Lead.id == lead_id, Lead.user_id == current_user.id)
        .first()
    )
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found.")
    is_saved = (
        db.query(SavedLead)
        .filter(SavedLead.user_id == current_user.id, SavedLead.lead_id == lead.id)
        .first()
        is not None
    )
    return _serialize_lead(lead, {lead.id} if is_saved else set())


@leads_router.post("/api/leads/verify")
def verify_lead_contact(
    payload: VerifyLeadRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Verify an email and/or phone number and optionally update a persisted lead."""
    verifier = ContactVerifier()
    lead: Optional[Lead] = None

    email_to_check = payload.email
    phone_to_check = payload.phone
    if payload.lead_id is not None:
        lead = (
            db.query(Lead)
            .options(joinedload(Lead.company))
            .filter(Lead.id == payload.lead_id, Lead.user_id == current_user.id)
            .first()
        )
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found.")
        email_to_check = email_to_check if email_to_check is not None else lead.email
        phone_to_check = phone_to_check if phone_to_check is not None else lead.phone

    email_res = verifier.verify_email(email_to_check, perform_dns=True)
    phone_res = verifier.verify_phone(phone_to_check, country_hint=payload.country_hint)
    overall = aggregate_verification_status(email_res.status, phone_res.status)

    if lead is not None:
        lead.email = email_res.email
        lead.phone = phone_res.normalized_phone
        lead.email_status = email_res.status
        lead.phone_status = phone_res.status
        lead.verification_status = overall
        db.commit()

    return {
        "overall_status": overall,
        "email": {
            "value": email_res.email,
            "status": email_res.status,
            "syntax_valid": email_res.syntax_valid,
            "domain_exists": email_res.domain_exists,
            "has_mx_records": email_res.has_mx_records,
            "is_disposable": email_res.is_disposable,
            "mx_hosts": email_res.mx_hosts,
            "notes": email_res.notes,
            "checked_at": email_res.checked_at.isoformat(),
        },
        "phone": {
            "value": phone_res.normalized_phone,
            "status": phone_res.status,
            "is_valid_format": phone_res.is_valid_format,
            "country_code": phone_res.country_code,
            "number_type": phone_res.number_type,
            "notes": phone_res.notes,
            "checked_at": phone_res.checked_at.isoformat(),
        },
    }


@leads_router.post("/api/leads/score")
def rescore_lead(
    payload: ScoreLeadRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Recalculate a lead's explainable 0-100 score against given or original search criteria."""
    lead = (
        db.query(Lead)
        .options(joinedload(Lead.company), joinedload(Lead.sources), joinedload(Lead.search))
        .filter(Lead.id == payload.lead_id, Lead.user_id == current_user.id)
        .first()
    )
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found.")

    search = lead.search
    target_industry = payload.target_industry or (search.industry if search else lead.company.industry)
    target_roles = payload.target_roles or (search.target_roles if search else [lead.designation])
    target_location = payload.target_location or (search.location if search else (lead.company.location or "Global"))
    target_size = payload.target_company_size or (search.company_size if search else None)

    sources_dicts = [{"source_type": s.source_type} for s in (lead.sources or [])]
    score_res = score_lead(
        lead_industry=lead.company.industry,
        target_industry=target_industry,
        lead_designation=lead.designation,
        target_roles=target_roles,
        lead_location=lead.company.location or "",
        target_location=target_location,
        company_description=lead.company.description,
        company_website=lead.company.website,
        company_employee_count=lead.company.employee_count,
        target_company_size=target_size,
        email=lead.email,
        email_status=lead.email_status,
        phone=lead.phone,
        phone_status=lead.phone_status,
        linkedin_url=lead.linkedin_url,
        sources=sources_dicts,
    )

    lead.lead_score = score_res["total_score"]
    lead.lead_status = score_res["lead_status"]
    lead.score_breakdown = score_res
    lead.missing_fields = score_res["missing_fields"]
    db.commit()

    return {"lead_id": lead.id, **score_res}


@leads_router.post("/api/leads/save")
def toggle_save_lead(
    payload: SaveLeadRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Bookmark or unbookmark a lead for the current user."""
    lead = db.query(Lead).filter(Lead.id == payload.lead_id, Lead.user_id == current_user.id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found.")

    existing = (
        db.query(SavedLead)
        .filter(SavedLead.user_id == current_user.id, SavedLead.lead_id == lead.id)
        .first()
    )
    if payload.save and not existing:
        db.add(SavedLead(user_id=current_user.id, lead_id=lead.id))
        db.commit()
    elif not payload.save and existing:
        db.delete(existing)
        db.commit()

    return {"lead_id": lead.id, "is_saved": payload.save}


@leads_router.delete("/api/leads/{lead_id}")
def delete_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Delete a lead (data deletion control)."""
    lead = db.query(Lead).filter(Lead.id == lead_id, Lead.user_id == current_user.id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found.")
    db.delete(lead)
    db.commit()
    return {"deleted": True, "lead_id": lead_id}


def _parse_ids(ids: Optional[str]) -> Optional[List[int]]:
    if not ids:
        return None
    parsed: List[int] = []
    for part in ids.split(","):
        part = part.strip()
        if part.isdigit():
            parsed.append(int(part))
    return parsed or None


@leads_router.get("/api/export/csv")
def export_csv(
    ids: Optional[str] = Query(default=None),
    search_id: Optional[int] = Query(default=None),
    verified_only: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """Export selected or filtered leads to CSV with full source attribution."""
    leads, _ = _query_filtered_leads(
        db,
        current_user.id,
        search_id=search_id,
        verified_only=verified_only,
        lead_ids=_parse_ids(ids),
    )
    data = export_leads_to_csv(leads)
    return Response(
        content=data,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="leadgen_qualified_leads.csv"'},
    )


@leads_router.get("/api/export/excel")
def export_excel(
    ids: Optional[str] = Query(default=None),
    search_id: Optional[int] = Query(default=None),
    verified_only: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """Export selected or filtered leads to an Excel (.xlsx) workbook."""
    leads, _ = _query_filtered_leads(
        db,
        current_user.id,
        search_id=search_id,
        verified_only=verified_only,
        lead_ids=_parse_ids(ids),
    )
    data = export_leads_to_excel(leads)
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="leadgen_qualified_leads.xlsx"'},
    )


@leads_router.get("/api/analytics/summary")
def get_analytics_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Return aggregated analytics metrics and chart series for the current user."""
    leads = (
        db.query(Lead)
        .options(joinedload(Lead.company))
        .filter(Lead.user_id == current_user.id)
        .all()
    )

    total_leads = len(leads)
    qualified_leads = sum(1 for l in leads if l.lead_score >= 60)
    high_quality_leads = sum(1 for l in leads if l.lead_score >= 80)
    verified_emails = sum(
        1 for l in leads if l.email_status in {"Verified", "Deliverability Check Passed"}
    )
    available_phones = sum(1 for l in leads if l.phone and l.phone != "Not Available")
    company_ids = {l.company_id for l in leads}
    saved_count = db.query(SavedLead).filter(SavedLead.user_id == current_user.id).count()

    by_industry: Dict[str, int] = {}
    by_designation: Dict[str, int] = {}
    quality_tiers = {
        "High (80-100)": 0,
        "Medium (60-79)": 0,
        "Low (40-59)": 0,
        "Poor (0-39)": 0,
    }

    for l in leads:
        ind = l.company.industry if l.company else "Other"
        by_industry[ind] = by_industry.get(ind, 0) + 1
        by_designation[l.designation] = by_designation.get(l.designation, 0) + 1
        if l.lead_score >= 80:
            quality_tiers["High (80-100)"] += 1
        elif l.lead_score >= 60:
            quality_tiers["Medium (60-79)"] += 1
        elif l.lead_score >= 40:
            quality_tiers["Low (40-59)"] += 1
        else:
            quality_tiers["Poor (0-39)"] += 1

    recent_searches = (
        db.query(Search)
        .filter(Search.user_id == current_user.id)
        .order_by(Search.created_at.desc())
        .limit(5)
        .all()
    )

    return {
        "kpis": {
            "total_leads": total_leads,
            "qualified_leads": qualified_leads,
            "high_quality_leads": high_quality_leads,
            "verified_emails": verified_emails,
            "available_phones": available_phones,
            "companies_discovered": len(company_ids),
            "saved_leads": saved_count,
        },
        "industry_distribution": [
            {"name": k, "value": v} for k, v in sorted(by_industry.items(), key=lambda x: -x[1])
        ],
        "designation_distribution": [
            {"name": k, "value": v} for k, v in sorted(by_designation.items(), key=lambda x: -x[1])[:8]
        ],
        "quality_distribution": [
            {"name": k, "value": v} for k, v in quality_tiers.items()
        ],
        "recent_searches": [
            {
                "id": s.id,
                "industry": s.industry,
                "location": s.location,
                "target_roles": s.target_roles or [],
                "job_status": s.job_status,
                "mode": s.mode,
                "created_at": s.created_at.isoformat(),
            }
            for s in recent_searches
        ],
    }
