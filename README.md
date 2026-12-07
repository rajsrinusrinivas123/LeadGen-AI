# LeadGen AI – Intelligent B2B Lead Discovery & Qualification Platform

LeadGen AI is a full-stack B2B prospecting and lead qualification platform built with **FastAPI**, **Python**, **SQLAlchemy**, **React**, **TypeScript**, **Tailwind CSS**, **Framer Motion**, **Lucide React**, and **Recharts**.

It discovers business leads from legitimate public web sources, evaluates contact deliverability without fabricating contact information, scores every lead on an explainable 100-point rubric, preserves per-field source attribution, and exports qualified leads to CSV or Excel (`.xlsx`).

---

## Key Capabilities

1. **Authentication & User Isolation**
   - Registration, login, logout, PBKDF2-SHA256 password hashing, and JWT-protected routes.
   - Isolated per-user search history, leads, and saved bookmarks.
2. **Multi-Filter Lead Discovery Engine**
   - Industry (preset + custom), target job roles (multi-select + custom), location (country, state, city, custom), company size, employee count, company type, years in business, and qualification thresholds.
   - Asynchronous background job execution (`Pending` → `Running` → `Completed` / `Failed`) with live progress polling.
3. **Modular Research & Responsible Collection**
   - `web_research/`: Google Programmable Search Engine integration + `Requests`/`BeautifulSoup4` public page & contact extraction, `robots.txt` compliance, and per-domain rate limiting.
   - `linkedin_integration/`: Authorized LinkedIn API / compliant B2B provider hook. Never bypasses authentication, CAPTCHAs, or anti-bot protections; displays `"Not Available"` when unavailable.
   - **Transparent Demo Mode**: When live Search API credentials are absent, the platform runs in clearly labeled Demo Sample Mode (`is_demo=True`) using RFC-2606 `.example` records—never misrepresenting sample data as live scraped leads.
4. **Contact Verification (`contact_verification/`)**
   - Email RFC syntax check, disposable domain detection, live DNS MX record lookup (`dnspython`), and optional external verification API (e.g. Hunter).
   - International phone validation and formatting (`phonenumbers`).
   - Strict status taxonomy: `Verified`, `Deliverability Check Passed`, `Unverified`, `Invalid`, `Not Available`.
5. **Explainable 100-Point AI Lead Scoring (`lead_scoring/` & `ai_research/`)**
   - Industry Match (25) + Designation Match (25) + Location Match (15) + Company Relevance (15) + Contact Info Quality (10) + Source Reliability (10).
   - Tiers: High (80–100), Medium (60–79), Low (40–59), Poor (0–39).
   - Optional Google Gemini integration (`GEMINI_API_KEY`) for query planning and qualification summaries with a deterministic fallback.
6. **Evidence Inspection, Analytics & Export**
   - Accessible `<dialog>` Lead Evidence inspector showing score breakdowns, missing fields, conflict flags, and source URLs with collection timestamps.
   - Recharts analytics dashboard + CSV and formatted Excel (`.xlsx`) export.

---

## Project Structure

```text
leadgen-ai/
├── .env.example
├── database/
│   └── schema.sql            # PostgreSQL DDL schema
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py           # FastAPI entrypoint
│   │   ├── authentication/   # Auth, PBKDF2 hashing, JWT
│   │   ├── search_engine/    # Search routes & Pydantic schemas
│   │   ├── web_research/     # robots.txt, rate limiter, CSE & BS4 scraper
│   │   ├── linkedin_integration/
│   │   ├── company_extraction/
│   │   ├── contact_verification/
│   │   ├── ai_research/      # Google Gemini engine
│   │   ├── lead_scoring/     # 100-point explainable rubric
│   │   ├── export/           # CSV & Excel (.xlsx)
│   │   ├── database/         # SQLAlchemy models & session
│   │   ├── pipeline.py       # Async background job orchestrator
│   │   └── leads_router.py   # Leads, verify, score, save, export, analytics
│   └── tests/
└── frontend/
    ├── package.json
    └── src/
        ├── components/
        ├── context/
        ├── services/
        └── types/
```

---

## Setup & Installation

### 1. Environment Configuration
Copy `.env.example` to `.env` in the repository root and configure your keys:
```bash
cp .env.example .env
```
- If `DATABASE_URL` is omitted, the backend defaults to a local SQLite database (`backend/leadgen_ai.db`). For PostgreSQL, set `DATABASE_URL=postgresql://...` and apply `database/schema.sql`.
- Set `JWT_SECRET` to a secure random string.
- Optionally set `GEMINI_API_KEY`, `SEARCH_API_KEY`, `SEARCH_ENGINE_ID`, `EMAIL_VERIFICATION_API_KEY`, and `LINKEDIN_ACCESS_TOKEN`.

### 2. Backend Setup (Python 3.11+)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup (Node.js 20+)
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser (Vite proxies `/api` requests to `http://127.0.0.1:8000`).

### 4. Running Automated Tests
```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```
