"""End-to-end API acceptance workflow test using FastAPI TestClient."""

import io
import os
import tempfile
import time

from openpyxl import load_workbook

# Isolate test database before importing app
_TMP_DB = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_TMP_DB.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP_DB.name}"
os.environ["JWT_SECRET"] = "test-jwt-secret-key-for-automated-suite"
os.environ["ENABLE_DEMO_FALLBACK"] = "true"

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


def test_full_acceptance_workflow():
    with TestClient(app) as client:
        # 1. Register & Login
        reg_resp = client.post(
            "/api/auth/register",
            json={
                "name": "Priya Test",
                "email": "priya.test@leadgenai.example",
                "password": "StrongPassword#123",
            },
        )
        assert reg_resp.status_code == 201
        token = reg_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Verify protected route rejection without token
        assert client.get("/api/leads").status_code == 401

        # 2. User selects Real Estate, Founder + CTO, Bengaluru, 10-500 employees & clicks Find Leads
        search_resp = client.post(
            "/api/search/create",
            headers=headers,
            json={
                "industry": "Real Estate",
                "target_roles": ["Founder", "CTO"],
                "city": "Bengaluru",
                "country": "India",
                "company_size": "10-500",
                "research_mode": "demo",
            },
        )
        assert search_resp.status_code == 202
        search_id = search_resp.json()["search_id"]

        # 3. Poll job completion
        job_data = None
        for _ in range(25):
            job_resp = client.get(f"/api/search/jobs/{search_id}", headers=headers)
            assert job_resp.status_code == 200
            job_data = job_resp.json()
            if job_data["job_status"] == "Completed":
                break
            time.sleep(0.1)

        assert job_data is not None
        assert job_data["job_status"] == "Completed"
        assert job_data["mode"] == "demo"
        assert job_data["lead_count"] >= 3

        # 4. Fetch leads and inspect evidence
        leads_resp = client.get(f"/api/leads?search_id={search_id}", headers=headers)
        assert leads_resp.status_code == 200
        leads = leads_resp.json()
        assert len(leads) >= 3

        first_lead = leads[0]
        assert first_lead["is_demo"] is True
        assert first_lead["lead_score"] > 0
        assert len(first_lead["sources"]) >= 1
        assert "breakdown" in first_lead["score_breakdown"]

        detail_resp = client.get(f"/api/leads/{first_lead['id']}", headers=headers)
        assert detail_resp.status_code == 200
        assert detail_resp.json()["company"]["industry"] == "Real Estate"

        # 5. Save lead & Verify endpoint
        save_resp = client.post(
            "/api/leads/save",
            headers=headers,
            json={"lead_id": first_lead["id"], "save": True},
        )
        assert save_resp.status_code == 200
        assert save_resp.json()["is_saved"] is True

        verify_resp = client.post(
            "/api/leads/verify",
            headers=headers,
            json={"lead_id": first_lead["id"]},
        )
        assert verify_resp.status_code == 200
        assert verify_resp.json()["overall_status"] in {
            "Verified",
            "Deliverability Check Passed",
            "Unverified",
            "Invalid",
            "Not Available",
        }

        # 6. Export CSV & Excel (.xlsx)
        csv_resp = client.get(f"/api/export/csv?search_id={search_id}", headers=headers)
        assert csv_resp.status_code == 200
        assert "Full Name" in csv_resp.text

        xlsx_resp = client.get(f"/api/export/excel?search_id={search_id}", headers=headers)
        assert xlsx_resp.status_code == 200
        wb = load_workbook(io.BytesIO(xlsx_resp.content))
        ws = wb["Qualified Leads"]
        assert ws.max_row >= 4

        # 7. Analytics summary & Search history
        analytics_resp = client.get("/api/analytics/summary", headers=headers)
        assert analytics_resp.status_code == 200
        assert analytics_resp.json()["kpis"]["total_leads"] >= 3

        history_resp = client.get("/api/search/history", headers=headers)
        assert history_resp.status_code == 200
        assert len(history_resp.json()) >= 1

        # 8. Delete one lead
        del_resp = client.delete(f"/api/leads/{leads[-1]['id']}", headers=headers)
        assert del_resp.status_code == 200
        assert del_resp.json()["deleted"] is True
