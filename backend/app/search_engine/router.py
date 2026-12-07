"""Search creation, history, and async job status endpoints."""

from typing import List
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.authentication.dependencies import get_current_user
from app.config import get_settings
from app.database.models import Lead, Search, User
from app.database.session import get_db
from app.pipeline import run_research_job
from app.search_engine.schemas import SearchCreateResponse, SearchFilters, SearchHistoryItem

router = APIRouter(prefix="/api/search", tags=["Search Engine"])


@router.post("/create", response_model=SearchCreateResponse, status_code=202)
def create_search(
    payload: SearchFilters,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SearchCreateResponse:
    """Create a search request and trigger the async background lead discovery job."""
    settings = get_settings()
    has_live_keys = bool(settings.search_api_key and settings.search_engine_id)
    initial_mode = "live" if (payload.research_mode == "live" or (payload.research_mode == "auto" and has_live_keys)) else "demo"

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


@router.get("/history", response_model=List[SearchHistoryItem])
def get_search_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[SearchHistoryItem]:
    """Return authenticated user's search history with lead counts."""
    searches = (
        db.query(Search)
        .filter(Search.user_id == current_user.id)
        .order_by(Search.created_at.desc())
        .limit(50)
        .all()
    )
    counts_rows = (
        db.query(Lead.search_id, func.count(Lead.id))
        .filter(Lead.user_id == current_user.id, Lead.search_id.isnot(None))
        .group_by(Lead.search_id)
        .all()
    )
    counts = {sid: cnt for sid, cnt in counts_rows}

    return [
        SearchHistoryItem(
            id=s.id,
            industry=s.industry,
            target_roles=s.target_roles or [],
            location=s.location,
            company_size=s.company_size,
            filters=s.filters or {},
            job_status=s.job_status,
            progress_percent=s.progress_percent,
            status_message=s.status_message,
            mode=s.mode,
            error_message=s.error_message,
            lead_count=counts.get(s.id, 0),
            created_at=s.created_at,
            completed_at=s.completed_at,
        )
        for s in searches
    ]


@router.get("/jobs/{search_id}", response_model=SearchHistoryItem)
def get_search_job_status(
    search_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SearchHistoryItem:
    """Poll status and progress of an asynchronous research job."""
    s = db.query(Search).filter(Search.id == search_id, Search.user_id == current_user.id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Search job not found.")

    lead_count = db.query(func.count(Lead.id)).filter(Lead.search_id == s.id, Lead.user_id == current_user.id).scalar() or 0
    return SearchHistoryItem(
        id=s.id,
        industry=s.industry,
        target_roles=s.target_roles or [],
        location=s.location,
        company_size=s.company_size,
        filters=s.filters or {},
        job_status=s.job_status,
        progress_percent=s.progress_percent,
        status_message=s.status_message,
        mode=s.mode,
        error_message=s.error_message,
        lead_count=lead_count,
        created_at=s.created_at,
        completed_at=s.completed_at,
    )
