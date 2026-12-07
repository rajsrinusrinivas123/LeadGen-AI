"""Structured data normalization, duplicate detection, and conflict flagging."""

import re
from typing import Any, Dict, List, Tuple
from urllib.parse import urlparse


def clean_website_url(url: str | None) -> str:
    """Normalize a company website URL or return 'Not Available'."""
    if not url or url.strip().lower() in {"", "not available", "n/a", "none"}:
        return "Not Available"
    raw = url.strip()
    if not raw.startswith(("http://", "https://")):
        raw = f"https://{raw}"
    parsed = urlparse(raw)
    if not parsed.netloc:
        return "Not Available"
    return f"{parsed.scheme}://{parsed.netloc.lower()}{parsed.path.rstrip('/')}" if parsed.path not in {"", "/"} else f"{parsed.scheme}://{parsed.netloc.lower()}"


def extract_domain(url: str | None) -> str:
    """Return bare lowercase domain without www."""
    cleaned = clean_website_url(url)
    if cleaned == "Not Available":
        return ""
    host = urlparse(cleaned).netloc.lower()
    return host[4:] if host.startswith("www.") else host


def normalize_text(value: str | None, fallback: str = "Not Available") -> str:
    """Normalize whitespace and handle empty values consistently."""
    if not value:
        return fallback
    cleaned = re.sub(r"\s+", " ", value).strip()
    return cleaned if cleaned else fallback


def deduplicate_leads(candidates: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], int]:
    """Deduplicate lead candidates by normalized (name + company) or email.

    Returns (unique_leads, duplicate_count).
    """
    seen_keys: set[str] = set()
    unique: List[Dict[str, Any]] = []
    duplicates = 0

    for item in candidates:
        name_key = re.sub(r"[^a-z0-9]", "", (item.get("full_name") or "").lower())
        comp_key = re.sub(r"[^a-z0-9]", "", (item.get("company_name") or "").lower())
        email_val = (item.get("email") or "").strip().lower()

        primary_key = f"{name_key}::{comp_key}"
        email_key = f"email::{email_val}" if email_val and email_val != "not available" else ""

        if primary_key in seen_keys or (email_key and email_key in seen_keys):
            duplicates += 1
            continue

        seen_keys.add(primary_key)
        if email_key:
            seen_keys.add(email_key)
        unique.append(item)

    return unique, duplicates


def detect_source_conflicts(lead_data: Dict[str, Any], source_observations: List[Dict[str, Any]]) -> List[str]:
    """Compare extracted attributes across sources and flag disagreements for manual review."""
    conflicts: List[str] = []
    if not source_observations:
        return conflicts

    designations = {
        obs.get("designation", "").strip().lower()
        for obs in source_observations
        if obs.get("designation")
    }
    if len(designations) > 1:
        pretty = ", ".join(sorted({obs["designation"].strip() for obs in source_observations if obs.get("designation")}))
        conflicts.append(f"Designation differs across sources ({pretty}) — flagged for manual review.")

    emails = {
        obs.get("email", "").strip().lower()
        for obs in source_observations
        if obs.get("email") and obs.get("email", "").strip().lower() != "not available"
    }
    if len(emails) > 1:
        conflicts.append(f"Multiple differing emails found ({', '.join(sorted(emails))}) — verify primary inbox.")

    phones = {
        re.sub(r"\D", "", obs.get("phone", ""))
        for obs in source_observations
        if obs.get("phone") and obs.get("phone", "").strip().lower() != "not available"
    }
    if len(phones) > 1:
        conflicts.append("Conflicting phone numbers reported across public sources — flagged for manual review.")

    return conflicts
