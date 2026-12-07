"""Email and phone verification module.

Enforces strict epistemic honesty:
- Never guesses email addresses or phone numbers.
- Never marks an extracted contact as 'Verified' solely because it was scraped.
- Statuses: Verified | Deliverability Check Passed | Unverified | Invalid | Not Available
"""

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Optional

import dns.resolver
import phonenumbers
import requests

from app.config import get_settings

logger = logging.getLogger(__name__)

_EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")

_DISPOSABLE_DOMAINS = {
    "mailinator.com",
    "guerrillamail.com",
    "10minutemail.com",
    "temp-mail.org",
    "tempmail.com",
    "yopmail.com",
    "throwawaymail.com",
    "trashmail.com",
    "sharklasers.com",
}


@dataclass
class EmailVerificationResult:
    email: str
    status: str  # Verified | Deliverability Check Passed | Unverified | Invalid | Not Available
    syntax_valid: bool = False
    domain_exists: bool = False
    has_mx_records: bool = False
    is_disposable: bool = False
    mx_hosts: List[str] = field(default_factory=list)
    provider_used: str = "Local Syntax & DNS MX"
    notes: str = ""
    checked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class PhoneVerificationResult:
    phone: str
    normalized_phone: str
    status: str  # Verified | Deliverability Check Passed | Unverified | Invalid | Not Available
    is_valid_format: bool = False
    country_code: Optional[str] = None
    number_type: str = "Unknown"
    notes: str = ""
    checked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class ContactVerifier:
    """Verify business email addresses and normalize/validate business phone numbers."""

    def __init__(self) -> None:
        self._settings = get_settings()

    def verify_email(self, email: Optional[str], perform_dns: bool = True) -> EmailVerificationResult:
        """Validate syntax, check disposable domains, query MX records, and optionally call API."""
        if not email or email.strip().lower() in {"", "not available", "n/a", "none"}:
            return EmailVerificationResult(
                email="Not Available",
                status="Not Available",
                notes="No publicly listed business email was found.",
            )

        cleaned = email.strip().lower()
        if not _EMAIL_REGEX.match(cleaned):
            return EmailVerificationResult(
                email=cleaned,
                status="Invalid",
                syntax_valid=False,
                notes="Email failed RFC syntax validation.",
            )

        domain = cleaned.split("@", 1)[1]
        if domain in _DISPOSABLE_DOMAINS:
            return EmailVerificationResult(
                email=cleaned,
                status="Invalid",
                syntax_valid=True,
                is_disposable=True,
                notes="Disposable email domain detected.",
            )

        # Avoid outbound DNS lookup on synthetic RFC 2606 example domains
        if domain.endswith(".example") or domain in {"example.com", "example.org", "example.net"}:
            return EmailVerificationResult(
                email=cleaned,
                status="Unverified",
                syntax_valid=True,
                domain_exists=False,
                has_mx_records=False,
                notes="Syntax valid; sample/RFC-2606 domain cannot be verified via live MX.",
            )

        mx_hosts: List[str] = []
        has_mx = False
        domain_exists = False

        if perform_dns:
            resolver = dns.resolver.Resolver()
            resolver.lifetime = 3.0
            resolver.timeout = 2.0
            try:
                answers = resolver.resolve(domain, "MX")
                mx_hosts = sorted(str(r.exchange).rstrip(".") for r in answers)
                has_mx = len(mx_hosts) > 0
                domain_exists = True
            except (dns.resolver.NXDOMAIN, dns.resolver.NoNameservers):
                return EmailVerificationResult(
                    email=cleaned,
                    status="Invalid",
                    syntax_valid=True,
                    domain_exists=False,
                    has_mx_records=False,
                    notes=f"Domain '{domain}' does not exist or has no DNS records.",
                )
            except Exception as exc:
                logger.debug("DNS MX check inconclusive for %s: %s", domain, exc)

        # Optional third-party email verification API (e.g., Hunter.io)
        if self._settings.email_verification_api_key:
            try:
                resp = requests.get(
                    "https://api.hunter.io/v2/email-verifier",
                    params={"email": cleaned, "api_key": self._settings.email_verification_api_key},
                    timeout=8,
                )
                if resp.status_code == 200:
                    payload = resp.json().get("data", {})
                    api_status = payload.get("status")
                    if api_status == "valid":
                        return EmailVerificationResult(
                            email=cleaned,
                            status="Verified",
                            syntax_valid=True,
                            domain_exists=True,
                            has_mx_records=has_mx or True,
                            mx_hosts=mx_hosts,
                            provider_used="Hunter Email Verifier API",
                            notes="Mailbox verified via external verification provider.",
                        )
                    if api_status == "invalid":
                        return EmailVerificationResult(
                            email=cleaned,
                            status="Invalid",
                            syntax_valid=True,
                            domain_exists=domain_exists,
                            has_mx_records=has_mx,
                            mx_hosts=mx_hosts,
                            provider_used="Hunter Email Verifier API",
                            notes="External verification provider flagged mailbox as invalid.",
                        )
            except Exception as exc:
                logger.warning("External email verification API error: %s", exc)

        if has_mx:
            return EmailVerificationResult(
                email=cleaned,
                status="Deliverability Check Passed",
                syntax_valid=True,
                domain_exists=True,
                has_mx_records=True,
                mx_hosts=mx_hosts[:3],
                notes=f"Syntax valid and MX records confirmed ({mx_hosts[0]}). Mailbox-level SMTP check requires verification API.",
            )

        return EmailVerificationResult(
            email=cleaned,
            status="Unverified",
            syntax_valid=True,
            domain_exists=domain_exists,
            has_mx_records=False,
            notes="Syntax valid; MX deliverability could not be confirmed.",
        )

    def verify_phone(self, phone: Optional[str], country_hint: str = "IN") -> PhoneVerificationResult:
        """Validate phone format and normalize country code using Google libphonenumber."""
        if not phone or phone.strip().lower() in {"", "not available", "n/a", "none"}:
            return PhoneVerificationResult(
                phone="Not Available",
                normalized_phone="Not Available",
                status="Not Available",
                notes="No publicly listed business phone number was found.",
            )

        raw = phone.strip()
        try:
            parsed = phonenumbers.parse(raw, country_hint)
            if not phonenumbers.is_possible_number(parsed) or not phonenumbers.is_valid_number(parsed):
                return PhoneVerificationResult(
                    phone=raw,
                    normalized_phone=raw,
                    status="Invalid",
                    is_valid_format=False,
                    notes="Phone number failed international numbering plan validation.",
                )

            formatted = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
            region = phonenumbers.region_code_for_number(parsed)
            num_type = phonenumbers.number_type(parsed)
            type_label = {
                phonenumbers.PhoneNumberType.FIXED_LINE: "Business Landline",
                phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE: "Business Line / Mobile",
                phonenumbers.PhoneNumberType.MOBILE: "Mobile",
                phonenumbers.PhoneNumberType.TOLL_FREE: "Toll-Free Business Line",
            }.get(num_type, "Public Business Number")

            return PhoneVerificationResult(
                phone=raw,
                normalized_phone=formatted,
                status="Deliverability Check Passed",
                is_valid_format=True,
                country_code=region,
                number_type=type_label,
                notes=f"Valid {type_label} format normalized to {region or country_hint}. Carrier verification requires telecom API.",
            )
        except phonenumbers.NumberParseException:
            return PhoneVerificationResult(
                phone=raw,
                normalized_phone=raw,
                status="Invalid",
                is_valid_format=False,
                notes="Could not parse phone number with country code.",
            )


def aggregate_verification_status(email_status: str, phone_status: str) -> str:
    """Compute an overall lead verification status without overclaiming."""
    priority = {
        "Verified": 5,
        "Deliverability Check Passed": 4,
        "Unverified": 3,
        "Invalid": 2,
        "Not Available": 1,
    }
    if email_status == "Verified":
        return "Verified"
    if email_status == "Deliverability Check Passed" or phone_status == "Deliverability Check Passed":
        return "Deliverability Check Passed"
    if priority.get(email_status, 0) >= priority.get(phone_status, 0):
        return email_status
    return phone_status
