"""Clearly labeled sample/demo dataset used ONLY when live Search API keys are absent
or when the user explicitly chooses Demo Mode.

All domains use RFC-2606 '.example' suffixes or fictional sample records and are
tagged `is_demo=True` so they are never represented as live scraped or verified leads.
"""

from typing import Any, Dict, List


SAMPLE_RECORDS: List[Dict[str, Any]] = [
    # Real Estate — Bengaluru, India (10–500 employees)
    {
        "full_name": "Rohan Deshmukh",
        "designation": "Founder",
        "company_name": "NammaProp Tech Realty",
        "industry": "Real Estate",
        "company_description": "PropTech-enabled residential and commercial real estate advisory serving Bengaluru's Whitefield and Outer Ring Road corridors.",
        "website": "https://nammaprop.example",
        "company_location": "Bengaluru, Karnataka, India",
        "employee_count": "45-120",
        "company_type": "Private",
        "years_in_business": 7,
        "email": "rohan.deshmukh@nammaprop.example",
        "phone": "+91 80 4123 8910",
        "linkedin_url": "https://www.linkedin.com/in/rohan-deshmukh-sample",
        "sources": [
            {
                "source_type": "Official Company Website",
                "source_name": "NammaProp Leadership Page (Demo Sample)",
                "source_url": "https://nammaprop.example/leadership",
                "extracted_fields": ["full_name", "designation", "company_name", "company_description"],
                "verification_status": "Unverified",
            },
            {
                "source_type": "Official Contact Page",
                "source_name": "NammaProp Contact Directory (Demo Sample)",
                "source_url": "https://nammaprop.example/contact",
                "extracted_fields": ["email", "phone", "company_location"],
                "verification_status": "Unverified",
            },
            {
                "source_type": "Authorized LinkedIn Provider",
                "source_name": "Demo B2B Profile Mirror",
                "source_url": "https://www.linkedin.com/in/rohan-deshmukh-sample",
                "extracted_fields": ["linkedin_url", "designation"],
                "verification_status": "Unverified",
            },
        ],
        "observations": [
            {"designation": "Founder", "email": "rohan.deshmukh@nammaprop.example"},
        ],
    },
    {
        "full_name": "Ananya Krishnan",
        "designation": "CTO",
        "company_name": "IndiSpace Digital Estates",
        "industry": "Real Estate",
        "company_description": "Builds 3D virtual walkthroughs, RERA compliance automation, and CRM tooling for urban real estate developers in Bengaluru.",
        "website": "https://indispace.example",
        "company_location": "Bengaluru, Karnataka, India",
        "employee_count": "120-250",
        "company_type": "Startup",
        "years_in_business": 5,
        "email": "ananya.k@indispace.example",
        "phone": "+91 80 4980 2211",
        "linkedin_url": "https://www.linkedin.com/in/ananya-krishnan-sample",
        "sources": [
            {
                "source_type": "Official Company Website",
                "source_name": "IndiSpace Team & Engineering (Demo Sample)",
                "source_url": "https://indispace.example/team",
                "extracted_fields": ["full_name", "designation", "email", "company_description"],
                "verification_status": "Unverified",
            },
            {
                "source_type": "Public Business Directory",
                "source_name": "Bengaluru PropTech Registry (Demo Sample)",
                "source_url": "https://directory.example/indispace-digital-estates",
                "extracted_fields": ["company_name", "phone", "employee_count"],
                "verification_status": "Unverified",
            },
        ],
        "observations": [
            {"designation": "CTO", "email": "ananya.k@indispace.example"},
        ],
    },
    {
        "full_name": "Vikramaditya Rao",
        "designation": "Managing Director",
        "company_name": "Deccan Crest Developments",
        "industry": "Real Estate",
        "company_description": "Sustainable Grade-A commercial office spaces and mixed-use urban developments across Bengaluru and Hyderabad.",
        "website": "https://deccancrest.example",
        "company_location": "Bengaluru, Karnataka, India",
        "employee_count": "250-500",
        "company_type": "Private",
        "years_in_business": 14,
        "email": "v.rao@deccancrest.example",
        "phone": "Not Available",
        "linkedin_url": "Not Available",
        "sources": [
            {
                "source_type": "Official Company Website",
                "source_name": "Deccan Crest Board Page (Demo Sample)",
                "source_url": "https://deccancrest.example/about/board",
                "extracted_fields": ["full_name", "designation", "company_name", "email"],
                "verification_status": "Unverified",
            },
            {
                "source_type": "Public Business Directory",
                "source_name": "Karnataka Builders Index (Demo Sample)",
                "source_url": "https://builders-index.example/deccan-crest",
                "extracted_fields": ["full_name", "designation", "company_location"],
                "verification_status": "Unverified",
            },
        ],
        # Intentional multi-source designation discrepancy for manual review demonstration
        "observations": [
            {"designation": "Managing Director", "email": "v.rao@deccancrest.example"},
            {"designation": "CEO & Managing Director", "email": "v.rao@deccancrest.example"},
        ],
    },
    {
        "full_name": "Meera Nair",
        "designation": "Co-Founder & CEO",
        "company_name": "BrickLedger Analytics",
        "industry": "Real Estate",
        "company_description": "AI-assisted property valuation, title due-diligence, and institutional real estate portfolio intelligence based in Indiranagar, Bengaluru.",
        "website": "https://brickledger.example",
        "company_location": "Bengaluru, Karnataka, India",
        "employee_count": "20-80",
        "company_type": "Startup",
        "years_in_business": 4,
        "email": "meera@brickledger.example",
        "phone": "+91 80 2520 7740",
        "linkedin_url": "https://www.linkedin.com/in/meera-nair-sample",
        "sources": [
            {
                "source_type": "Official Company Website",
                "source_name": "BrickLedger About Us (Demo Sample)",
                "source_url": "https://brickledger.example/about",
                "extracted_fields": ["full_name", "designation", "email", "phone"],
                "verification_status": "Unverified",
            },
            {
                "source_type": "Authorized LinkedIn Provider",
                "source_name": "Demo B2B Profile Mirror",
                "source_url": "https://www.linkedin.com/in/meera-nair-sample",
                "extracted_fields": ["linkedin_url", "full_name", "designation"],
                "verification_status": "Unverified",
            },
        ],
        "observations": [
            {"designation": "Co-Founder & CEO", "email": "meera@brickledger.example"},
        ],
    },
    {
        "full_name": "Karthik Subramanian",
        "designation": "CTO",
        "company_name": "Skyline Infra Ventures",
        "industry": "Real Estate",
        "company_description": "Smart-building IoT management and residential township developer operating in North Bengaluru.",
        "website": "https://skylineinfra.example",
        "company_location": "Bengaluru, Karnataka, India",
        "employee_count": "80-200",
        "company_type": "Private",
        "years_in_business": 9,
        "email": "Not Available",
        "phone": "+91 80 4412 6600",
        "linkedin_url": "Not Available",
        "sources": [
            {
                "source_type": "Public Business Directory",
                "source_name": "Real Estate Tech Directory (Demo Sample)",
                "source_url": "https://proptech-dir.example/skyline-infra",
                "extracted_fields": ["full_name", "designation", "company_name", "phone"],
                "verification_status": "Unverified",
            },
        ],
        "observations": [],
    },
    # Information Technology
    {
        "full_name": "Siddharth Menon",
        "designation": "CTO",
        "company_name": "Kaveri Cloud Systems",
        "industry": "Information Technology",
        "company_description": "Enterprise observability, Kubernetes cost optimization, and DevSecOps automation platform.",
        "website": "https://kavericloud.example",
        "company_location": "Bengaluru, Karnataka, India",
        "employee_count": "50-200",
        "company_type": "Private",
        "years_in_business": 6,
        "email": "siddharth@kavericloud.example",
        "phone": "+91 80 4800 9120",
        "linkedin_url": "https://www.linkedin.com/in/siddharth-menon-sample",
        "sources": [
            {
                "source_type": "Official Company Website",
                "source_name": "Kaveri Cloud Leadership (Demo Sample)",
                "source_url": "https://kavericloud.example/company",
                "extracted_fields": ["full_name", "designation", "email", "phone"],
                "verification_status": "Unverified",
            },
        ],
        "observations": [],
    },
    {
        "full_name": "Priya Kulkarni",
        "designation": "Founder",
        "company_name": "VegaMesh AI Labs",
        "industry": "Information Technology",
        "company_description": "Applied enterprise data engineering and compliant RAG workflow infrastructure.",
        "website": "https://vegamesh.example",
        "company_location": "Pune, Maharashtra, India",
        "employee_count": "15-50",
        "company_type": "Startup",
        "years_in_business": 3,
        "email": "priya@vegamesh.example",
        "phone": "Not Available",
        "linkedin_url": "https://www.linkedin.com/in/priya-kulkarni-sample",
        "sources": [
            {
                "source_type": "Official Company Website",
                "source_name": "VegaMesh Team (Demo Sample)",
                "source_url": "https://vegamesh.example/about",
                "extracted_fields": ["full_name", "designation", "email"],
                "verification_status": "Unverified",
            },
        ],
        "observations": [],
    },
    # Healthcare
    {
        "full_name": "Dr. Arjun Verma",
        "designation": "CEO",
        "company_name": "ArogyaPulse Diagnostics",
        "industry": "Healthcare",
        "company_description": "Digital pathology and AI-triage diagnostics network partnering with multi-specialty hospitals.",
        "website": "https://arogyapulse.example",
        "company_location": "Bengaluru, Karnataka, India",
        "employee_count": "100-350",
        "company_type": "Private",
        "years_in_business": 8,
        "email": "arjun.verma@arogyapulse.example",
        "phone": "+91 80 4099 1122",
        "linkedin_url": "https://www.linkedin.com/in/arjun-verma-sample",
        "sources": [
            {
                "source_type": "Official Company Website",
                "source_name": "ArogyaPulse Executive Team (Demo Sample)",
                "source_url": "https://arogyapulse.example/leadership",
                "extracted_fields": ["full_name", "designation", "email", "phone"],
                "verification_status": "Unverified",
            },
        ],
        "observations": [],
    },
    # Finance
    {
        "full_name": "Neha Bhatia",
        "designation": "COO",
        "company_name": "FinBridge Treasury Solutions",
        "industry": "Finance",
        "company_description": "B2B treasury liquidity, automated GST reconciliation, and cross-border FX risk tools for mid-market CFOs.",
        "website": "https://finbridge.example",
        "company_location": "Mumbai, Maharashtra, India",
        "employee_count": "60-180",
        "company_type": "Private",
        "years_in_business": 6,
        "email": "neha.bhatia@finbridge.example",
        "phone": "+91 22 6120 8840",
        "linkedin_url": "https://www.linkedin.com/in/neha-bhatia-sample",
        "sources": [
            {
                "source_type": "Official Company Website",
                "source_name": "FinBridge Leadership (Demo Sample)",
                "source_url": "https://finbridge.example/about",
                "extracted_fields": ["full_name", "designation", "email", "phone"],
                "verification_status": "Unverified",
            },
        ],
        "observations": [],
    },
    # E-commerce
    {
        "full_name": "Raghavendra Hegde",
        "designation": "VP",
        "company_name": "CartCraft Commerce",
        "industry": "E-commerce",
        "company_description": "Headless D2C storefront infrastructure and omnichannel fulfillment automation.",
        "website": "https://cartcraft.example",
        "company_location": "Bengaluru, Karnataka, India",
        "employee_count": "40-150",
        "company_type": "Startup",
        "years_in_business": 5,
        "email": "raghav@cartcraft.example",
        "phone": "+91 80 4177 3300",
        "linkedin_url": "Not Available",
        "sources": [
            {
                "source_type": "Official Company Website",
                "source_name": "CartCraft Contact (Demo Sample)",
                "source_url": "https://cartcraft.example/contact",
                "extracted_fields": ["full_name", "designation", "email", "phone"],
                "verification_status": "Unverified",
            },
        ],
        "observations": [],
    },
]


def select_demo_candidates(
    industry: str,
    target_roles: List[str],
    location: str,
) -> List[Dict[str, Any]]:
    """Return relevant sample leads ordered by match to the requested industry/location/roles."""
    ind_low = (industry or "").strip().lower()
    loc_low = (location or "").strip().lower()
    roles_low = [r.strip().lower() for r in (target_roles or []) if r.strip()]

    scored: List[tuple[int, Dict[str, Any]]] = []
    for rec in SAMPLE_RECORDS:
        pts = 0
        rec_ind = rec["industry"].lower()
        if ind_low and (ind_low == rec_ind or ind_low in rec_ind or rec_ind in ind_low):
            pts += 50
        rec_loc = rec["company_location"].lower()
        if loc_low and any(tok in rec_loc for tok in loc_low.replace(",", " ").split() if len(tok) > 2):
            pts += 25
        rec_role = rec["designation"].lower()
        if roles_low and any(r in rec_role for r in roles_low):
            pts += 25
        scored.append((pts, rec))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    industry_matched = [rec for pts, rec in scored if pts >= 50]
    if industry_matched:
        return industry_matched
    matched = [rec for pts, rec in scored if pts >= 25]
    return matched if matched else [rec for _, rec in scored[:5]]
