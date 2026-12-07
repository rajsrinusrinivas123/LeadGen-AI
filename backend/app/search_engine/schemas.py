"""Pydantic schemas for search creation, lead responses, verification, and analytics."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class SearchFilters(BaseModel):
    """Structured search filters matching Section 4 requirements."""

    industry: str = Field(..., min_length=1, max_length=150)
    target_roles: List[str] = Field(default_factory=list)
    country: Optional[str] = None
    state: Optional[str] = None
    city: Optional[str] = None
    custom_location: Optional[str] = None
    location: Optional[str] = None
    company_size: Optional[str] = None
    employee_count: Optional[str] = None
    company_website: Optional[str] = None
    company_type: Optional[str] = None
    years_in_business: Optional[int] = Field(default=None, ge=0, le=300)
    email_available: bool = False
    phone_available: bool = False
    linkedin_available: bool = False
    verified_only: bool = False
    min_lead_score: int = Field(default=0, ge=0, le=100)
    research_mode: str = Field(default="auto")  # auto | live | demo

    def resolved_location(self) -> str:
        """Build a clean display location from location fields."""
        if self.location and self.location.strip():
            return self.location.strip()
        if self.custom_location and self.custom_location.strip():
            return self.custom_location.strip()
        parts = [p.strip() for p in [self.city, self.state, self.country] if p and p.strip()]
        return ", ".join(parts) if parts else "Global"


class SearchCreateResponse(BaseModel):
    search_id: int
    job_status: str
    progress_percent: int
    status_message: str
    mode: str
    created_at: datetime


class SearchHistoryItem(BaseModel):
    id: int
    industry: str
    target_roles: List[str]
    location: str
    company_size: Optional[str]
    filters: Dict[str, Any]
    job_status: str
    progress_percent: int
    status_message: Optional[str]
    mode: str
    error_message: Optional[str]
    lead_count: int = 0
    created_at: datetime
    completed_at: Optional[datetime]


class LeadSourceOut(BaseModel):
    id: int
    source_type: str
    source_name: str
    source_url: str
    extracted_fields: List[str]
    verification_status: str
    collected_at: datetime

    model_config = {"from_attributes": True}


class CompanyOut(BaseModel):
    id: int
    company_name: str
    industry: str
    description: Optional[str]
    website: Optional[str]
    location: Optional[str]
    employee_count: Optional[str]
    company_type: Optional[str]
    years_in_business: Optional[int]

    model_config = {"from_attributes": True}


class LeadOut(BaseModel):
    id: int
    search_id: Optional[int]
    full_name: str
    designation: str
    email: str
    phone: str
    linkedin_url: str
    email_status: str
    phone_status: str
    lead_score: int
    lead_status: str
    verification_status: str
    score_breakdown: Dict[str, Any]
    ai_summary: Optional[str]
    missing_fields: List[str]
    conflict_flags: List[str]
    is_demo: bool
    is_saved: bool = False
    created_at: datetime
    company: CompanyOut
    sources: List[LeadSourceOut]


class VerifyLeadRequest(BaseModel):
    lead_id: Optional[int] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    country_hint: str = "IN"


class ScoreLeadRequest(BaseModel):
    lead_id: int
    target_industry: Optional[str] = None
    target_roles: Optional[List[str]] = None
    target_location: Optional[str] = None
    target_company_size: Optional[str] = None


class SaveLeadRequest(BaseModel):
    lead_id: int
    save: bool = True
