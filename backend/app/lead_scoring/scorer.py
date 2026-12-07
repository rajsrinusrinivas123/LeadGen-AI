"""Explainable B2B Lead Scoring Algorithm (0-100 points).

Rubric:
- Industry match: 25 points
- Job designation match: 25 points
- Location match: 15 points
- Company relevance: 15 points
- Contact information quality: 10 points
- Source reliability: 10 points

Classification:
- 80-100: High-quality lead
- 60-79:  Medium-quality lead
- 40-59:  Low-quality lead
- 0-39:   Poor-quality lead
"""

import re
from typing import Any, Dict, List, Optional


def classify_lead_score(score: int) -> str:
    """Map numeric 0-100 score to qualification tier."""
    if score >= 80:
        return "High-quality lead"
    if score >= 60:
        return "Medium-quality lead"
    if score >= 40:
        return "Low-quality lead"
    return "Poor-quality lead"


def _parse_size_range(size_str: Optional[str]) -> Optional[tuple[int, int]]:
    if not size_str:
        return None
    cleaned = size_str.replace(",", "").strip()
    plus_match = re.match(r"^(\d+)\+$", cleaned)
    if plus_match:
        return (int(plus_match.group(1)), 10_000_000)
    nums = [int(n) for n in re.findall(r"\d+", cleaned)]
    if len(nums) >= 2:
        return (min(nums[0], nums[1]), max(nums[0], nums[1]))
    if len(nums) == 1:
        return (nums[0], nums[0])
    return None


def score_lead(
    *,
    lead_industry: str,
    target_industry: str,
    lead_designation: str,
    target_roles: List[str],
    lead_location: str,
    target_location: str,
    company_description: Optional[str],
    company_website: Optional[str],
    company_employee_count: Optional[str],
    target_company_size: Optional[str],
    email: str,
    email_status: str,
    phone: str,
    phone_status: str,
    linkedin_url: str,
    sources: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Evaluate a lead across 6 transparent dimensions totaling 100 points."""
    reasons: List[str] = []
    missing_fields: List[str] = []

    # 1. Industry match (25 pts)
    li = (lead_industry or "").strip().lower()
    ti = (target_industry or "").strip().lower()
    if ti and li and (ti == li or ti in li or li in ti):
        industry_score = 25
        reasons.append(f"Exact industry alignment with '{target_industry}' (+25).")
    elif ti and li and any(w in li for w in ti.split() if len(w) > 3):
        industry_score = 16
        reasons.append(f"Partial industry overlap between '{lead_industry}' and '{target_industry}' (+16).")
    else:
        industry_score = 5
        reasons.append(f"Weak industry match ('{lead_industry}' vs '{target_industry}') (+5).")

    # 2. Job designation match (25 pts)
    ld = (lead_designation or "").strip().lower()
    roles_lower = [r.strip().lower() for r in (target_roles or []) if r.strip()]
    if not roles_lower:
        designation_score = 20
        reasons.append("No specific role constraint; decision-maker title recorded (+20).")
    elif any(r == ld or re.search(rf"\b{re.escape(r)}\b", ld) for r in roles_lower):
        designation_score = 25
        reasons.append(f"Direct role match for '{lead_designation}' (+25).")
    elif any(k in ld for k in ("founder", "ceo", "cto", "cio", "coo", "director", "vp", "head", "manager")):
        designation_score = 14
        reasons.append(f"Senior leadership role '{lead_designation}', though not an exact requested title (+14).")
    else:
        designation_score = 5
        reasons.append(f"Role '{lead_designation}' does not match requested executive titles (+5).")

    # 3. Location match (15 pts)
    ll = (lead_location or "").strip().lower()
    tl = (target_location or "").strip().lower()
    tl_tokens = [t.strip() for t in re.split(r"[,\s]+", tl) if len(t.strip()) > 2]
    if not tl or tl == "global":
        location_score = 12
        reasons.append("Broad/global location target (+12).")
    elif tl in ll or ll in tl or (tl_tokens and all(tok in ll for tok in tl_tokens)):
        location_score = 15
        reasons.append(f"Direct location match for '{lead_location}' (+15).")
    elif any(tok in ll for tok in tl_tokens):
        location_score = 11
        reasons.append(f"Regional location match in '{lead_location}' (+11).")
    else:
        location_score = 3
        reasons.append(f"Location '{lead_location}' differs from target '{target_location}' (+3).")

    # 4. Company relevance (15 pts)
    company_score = 0
    if company_website and company_website != "Not Available":
        company_score += 5
    else:
        missing_fields.append("Company Website")
    if company_description and len(company_description.strip()) > 25:
        company_score += 5
    else:
        missing_fields.append("Business Description")

    target_range = _parse_size_range(target_company_size)
    actual_range = _parse_size_range(company_employee_count)
    if target_range and actual_range:
        overlaps = actual_range[0] <= target_range[1] and target_range[0] <= actual_range[1]
        company_score += 5 if overlaps else 1
        if overlaps:
            reasons.append(f"Company headcount ({company_employee_count}) fits target size ({target_company_size}).")
        else:
            reasons.append(f"Company headcount ({company_employee_count}) is outside target size ({target_company_size}).")
    elif company_employee_count and company_employee_count != "Not Available":
        company_score += 4
    else:
        missing_fields.append("Employee Count")
        company_score += 2

    company_score = min(15, company_score)

    # 5. Contact information quality (10 pts)
    contact_score = 0
    if email == "Not Available" or email_status == "Not Available":
        missing_fields.append("Business Email")
    elif email_status == "Verified":
        contact_score += 5
    elif email_status == "Deliverability Check Passed":
        contact_score += 4
    elif email_status == "Unverified":
        contact_score += 2

    if phone == "Not Available" or phone_status == "Not Available":
        missing_fields.append("Business Phone")
    elif phone_status in {"Verified", "Deliverability Check Passed"}:
        contact_score += 3
    elif phone_status == "Unverified":
        contact_score += 1

    if linkedin_url == "Not Available":
        missing_fields.append("LinkedIn Profile")
    else:
        contact_score += 2

    contact_score = min(10, contact_score)

    # 6. Source reliability (10 pts)
    source_score = 0
    source_types = {(s.get("source_type") or "").lower() for s in sources}
    if any("official" in st or "company website" in st for st in source_types):
        source_score += 5
    if any("linkedin" in st or "authorized" in st for st in source_types):
        source_score += 3
    if len(sources) >= 2:
        source_score += 2
    elif len(sources) == 1 and source_score == 0:
        source_score += 4
    source_score = min(10, source_score)

    total_score = min(
        100,
        industry_score + designation_score + location_score + company_score + contact_score + source_score,
    )
    lead_status = classify_lead_score(total_score)

    return {
        "total_score": total_score,
        "lead_status": lead_status,
        "breakdown": {
            "industry_match": {"score": industry_score, "max": 25},
            "designation_match": {"score": designation_score, "max": 25},
            "location_match": {"score": location_score, "max": 15},
            "company_relevance": {"score": company_score, "max": 15},
            "contact_quality": {"score": contact_score, "max": 10},
            "source_reliability": {"score": source_score, "max": 10},
        },
        "reasons": reasons,
        "missing_fields": missing_fields,
        "intent_disclaimer": "Score reflects profile fit, verification quality, and source reliability—not buyer intent.",
    }
