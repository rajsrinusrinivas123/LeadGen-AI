"""Unit tests for contact verification, lead scoring, deduplication, and conflict detection."""

from app.company_extraction.normalizer import deduplicate_leads, detect_source_conflicts
from app.contact_verification.verifier import ContactVerifier, aggregate_verification_status
from app.lead_scoring.scorer import classify_lead_score, score_lead


def test_email_verification_statuses_never_overclaim():
    verifier = ContactVerifier()

    missing = verifier.verify_email("Not Available", perform_dns=False)
    assert missing.status == "Not Available"

    invalid = verifier.verify_email("not-an-email", perform_dns=False)
    assert invalid.status == "Invalid"

    disposable = verifier.verify_email("lead@mailinator.com", perform_dns=False)
    assert disposable.status == "Invalid"
    assert disposable.is_disposable is True

    sample_domain = verifier.verify_email("rohan@nammaprop.example", perform_dns=False)
    assert sample_domain.status == "Unverified"
    assert sample_domain.syntax_valid is True


def test_phone_verification_and_normalization():
    verifier = ContactVerifier()

    res_in = verifier.verify_phone("+91 80 4123 8910", country_hint="IN")
    assert res_in.is_valid_format is True
    assert res_in.country_code == "IN"
    assert res_in.status == "Deliverability Check Passed"
    assert res_in.normalized_phone.startswith("+91")

    res_missing = verifier.verify_phone("Not Available", country_hint="IN")
    assert res_missing.status == "Not Available"

    res_bad = verifier.verify_phone("123", country_hint="IN")
    assert res_bad.status == "Invalid"


def test_aggregate_verification_status():
    assert aggregate_verification_status("Verified", "Unverified") == "Verified"
    assert aggregate_verification_status("Unverified", "Deliverability Check Passed") == "Deliverability Check Passed"
    assert aggregate_verification_status("Not Available", "Not Available") == "Not Available"


def test_explainable_lead_scoring_rubric():
    res = score_lead(
        lead_industry="Real Estate",
        target_industry="Real Estate",
        lead_designation="Founder",
        target_roles=["Founder", "CTO"],
        lead_location="Bengaluru, Karnataka, India",
        target_location="Bengaluru, India",
        company_description="PropTech-enabled commercial real estate advisory in Bengaluru.",
        company_website="https://nammaprop.example",
        company_employee_count="45-120",
        target_company_size="10-500",
        email="rohan@nammaprop.example",
        email_status="Deliverability Check Passed",
        phone="+91 80 4123 8910",
        phone_status="Deliverability Check Passed",
        linkedin_url="https://www.linkedin.com/in/rohan-sample",
        sources=[
            {"source_type": "Official Company Website"},
            {"source_type": "Authorized LinkedIn Provider"},
        ],
    )
    assert res["total_score"] >= 90
    assert res["lead_status"] == "High-quality lead"
    assert res["breakdown"]["industry_match"]["score"] == 25
    assert res["breakdown"]["designation_match"]["score"] == 25
    assert res["breakdown"]["location_match"]["score"] == 15
    assert "buyer intent" in res["intent_disclaimer"].lower()


def test_score_classification_tiers():
    assert classify_lead_score(85) == "High-quality lead"
    assert classify_lead_score(65) == "Medium-quality lead"
    assert classify_lead_score(45) == "Low-quality lead"
    assert classify_lead_score(20) == "Poor-quality lead"


def test_deduplication_and_conflict_detection():
    candidates = [
        {"full_name": "Rohan Deshmukh", "company_name": "NammaProp", "email": "rohan@nammaprop.example"},
        {"full_name": "Rohan Deshmukh", "company_name": "NammaProp", "email": "rohan@nammaprop.example"},
        {"full_name": "Ananya Krishnan", "company_name": "IndiSpace", "email": "ananya@indispace.example"},
    ]
    unique, dups = deduplicate_leads(candidates)
    assert len(unique) == 2
    assert dups == 1

    conflicts = detect_source_conflicts(
        {},
        [
            {"designation": "Managing Director", "email": "v.rao@deccancrest.example"},
            {"designation": "CEO & Managing Director", "email": "v.rao@deccancrest.example"},
        ],
    )
    assert len(conflicts) == 1
    assert "Designation differs" in conflicts[0]
