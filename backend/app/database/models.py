"""SQLAlchemy ORM models matching database/schema.sql."""

from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database.session import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    """Registered platform user."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utc_now, nullable=False)

    searches = relationship("Search", back_populates="user", cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="user", cascade="all, delete-orphan")
    saved_leads = relationship("SavedLead", back_populates="user", cascade="all, delete-orphan")


class Search(Base):
    """Lead discovery search specification and async job status."""

    __tablename__ = "searches"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    industry = Column(String(150), nullable=False)
    target_roles = Column(JSON, nullable=False, default=list)
    location = Column(String(255), nullable=False)
    company_size = Column(String(100), nullable=True)
    filters = Column(JSON, nullable=False, default=dict)
    job_status = Column(String(30), nullable=False, default="Pending")
    progress_percent = Column(Integer, nullable=False, default=0)
    status_message = Column(String(500), default="Queued for research")
    mode = Column(String(30), nullable=False, default="demo")
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utc_now, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="searches")
    leads = relationship("Lead", back_populates="search")


class Company(Base):
    """Discovered B2B organization."""

    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), nullable=False, index=True)
    industry = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    website = Column(String(500), nullable=True)
    location = Column(String(255), nullable=True)
    employee_count = Column(String(100), nullable=True)
    company_type = Column(String(100), nullable=True)
    years_in_business = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utc_now, nullable=False)

    leads = relationship("Lead", back_populates="company", cascade="all, delete-orphan")


class Lead(Base):
    """Discovered decision-maker lead with verification, scoring, and evidence."""

    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    search_id = Column(Integer, ForeignKey("searches.id", ondelete="SET NULL"), nullable=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    full_name = Column(String(255), nullable=False)
    designation = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, default="Not Available")
    phone = Column(String(100), nullable=False, default="Not Available")
    linkedin_url = Column(String(500), nullable=False, default="Not Available")
    email_status = Column(String(50), nullable=False, default="Not Available")
    phone_status = Column(String(50), nullable=False, default="Not Available")
    lead_score = Column(Integer, nullable=False, default=0)
    lead_status = Column(String(50), nullable=False, default="Poor-quality lead")
    verification_status = Column(String(50), nullable=False, default="Not Available")
    score_breakdown = Column(JSON, nullable=False, default=dict)
    ai_summary = Column(Text, nullable=True)
    missing_fields = Column(JSON, nullable=False, default=list)
    conflict_flags = Column(JSON, nullable=False, default=list)
    is_demo = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=_utc_now, nullable=False)

    user = relationship("User", back_populates="leads")
    search = relationship("Search", back_populates="leads")
    company = relationship("Company", back_populates="leads")
    sources = relationship("LeadSource", back_populates="lead", cascade="all, delete-orphan")
    saved_entries = relationship("SavedLead", back_populates="lead", cascade="all, delete-orphan")


class LeadSource(Base):
    """Transparent source attribution record for a lead."""

    __tablename__ = "lead_sources"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    source_type = Column(String(100), nullable=False)
    source_name = Column(String(255), nullable=False, default="Public Web Source")
    source_url = Column(String(1000), nullable=False)
    extracted_fields = Column(JSON, nullable=False, default=list)
    verification_status = Column(String(50), nullable=False, default="Unverified")
    collected_at = Column(DateTime(timezone=True), default=_utc_now, nullable=False)

    lead = relationship("Lead", back_populates="sources")


class SavedLead(Base):
    """User-bookmarked lead."""

    __tablename__ = "saved_leads"
    __table_args__ = (UniqueConstraint("user_id", "lead_id", name="uq_saved_user_lead"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=_utc_now, nullable=False)

    user = relationship("User", back_populates="saved_leads")
    lead = relationship("Lead", back_populates="saved_entries")
