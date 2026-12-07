"""Export qualified leads and source evidence to CSV and Excel (.xlsx)."""

import csv
import io
from typing import Sequence

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from app.database.models import Lead

EXPORT_HEADERS = [
    "Lead ID",
    "Full Name",
    "Designation",
    "Company Name",
    "Industry",
    "Company Location",
    "Employee Count",
    "Company Website",
    "Business Description",
    "Business Email",
    "Email Verification Status",
    "Business Phone",
    "Phone Verification Status",
    "LinkedIn Profile URL",
    "Lead Score",
    "Lead Qualification Status",
    "Overall Verification Status",
    "Source URLs",
    "Record Type",
    "Collected At",
]


def _lead_to_row(lead: Lead) -> list:
    company = lead.company
    source_urls = "; ".join(
        f"[{s.source_type}] {s.source_url}" for s in (lead.sources or [])
    ) or "Not Available"
    return [
        lead.id,
        lead.full_name,
        lead.designation,
        company.company_name if company else "Not Available",
        company.industry if company else "Not Available",
        company.location if company and company.location else "Not Available",
        company.employee_count if company and company.employee_count else "Not Available",
        company.website if company and company.website else "Not Available",
        company.description if company and company.description else "Not Available",
        lead.email,
        lead.email_status,
        lead.phone,
        lead.phone_status,
        lead.linkedin_url,
        lead.lead_score,
        lead.lead_status,
        lead.verification_status,
        source_urls,
        "Demo Sample Record" if lead.is_demo else "Live Research Record",
        lead.created_at.isoformat() if lead.created_at else "",
    ]


def export_leads_to_csv(leads: Sequence[Lead]) -> bytes:
    """Serialize leads with evidence into UTF-8 CSV bytes."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(EXPORT_HEADERS)
    for lead in leads:
        writer.writerow(_lead_to_row(lead))
    return buffer.getvalue().encode("utf-8-sig")


def export_leads_to_excel(leads: Sequence[Lead]) -> bytes:
    """Serialize leads with formatting and source attribution into an Excel (.xlsx) workbook."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Qualified Leads"

    header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=11)

    ws.append(EXPORT_HEADERS)
    for col_idx in range(1, len(EXPORT_HEADERS) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="left", vertical="center")

    for lead in leads:
        ws.append(_lead_to_row(lead))

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{chr(64 + len(EXPORT_HEADERS))}{max(1, len(leads) + 1)}"

    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter
        for cell in col:
            val_str = str(cell.value or "")
            if len(val_str) > max_len:
                max_len = len(val_str)
        ws.column_dimensions[col_letter].width = min(max(max_len + 3, 14), 48)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output.getvalue()
