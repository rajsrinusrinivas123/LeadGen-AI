-- LeadGen AI PostgreSQL Schema
-- Matches Users, Searches, Companies, Leads, LeadSources, SavedLeads + SearchJobs

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS searches (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    industry VARCHAR(150) NOT NULL,
    target_roles JSONB NOT NULL DEFAULT '[]',
    location VARCHAR(255) NOT NULL,
    company_size VARCHAR(100),
    filters JSONB NOT NULL DEFAULT '{}',
    job_status VARCHAR(30) NOT NULL DEFAULT 'Pending',
    progress_percent INTEGER NOT NULL DEFAULT 0,
    status_message VARCHAR(500) DEFAULT 'Queued for research',
    mode VARCHAR(30) NOT NULL DEFAULT 'demo',
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    completed_at TIMESTAMP WITH TIME ZONE
);

CREATE TABLE IF NOT EXISTS companies (
    id SERIAL PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL,
    industry VARCHAR(150) NOT NULL,
    description TEXT,
    website VARCHAR(500),
    location VARCHAR(255),
    employee_count VARCHAR(100),
    company_type VARCHAR(100),
    years_in_business INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_companies_name_loc ON companies(LOWER(company_name), LOWER(location));

CREATE TABLE IF NOT EXISTS leads (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    search_id INTEGER REFERENCES searches(id) ON DELETE SET NULL,
    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    full_name VARCHAR(255) NOT NULL,
    designation VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL DEFAULT 'Not Available',
    phone VARCHAR(100) NOT NULL DEFAULT 'Not Available',
    linkedin_url VARCHAR(500) NOT NULL DEFAULT 'Not Available',
    email_status VARCHAR(50) NOT NULL DEFAULT 'Not Available',
    phone_status VARCHAR(50) NOT NULL DEFAULT 'Not Available',
    lead_score INTEGER NOT NULL DEFAULT 0,
    lead_status VARCHAR(50) NOT NULL DEFAULT 'Poor-quality lead',
    verification_status VARCHAR(50) NOT NULL DEFAULT 'Not Available',
    score_breakdown JSONB NOT NULL DEFAULT '{}',
    ai_summary TEXT,
    missing_fields JSONB NOT NULL DEFAULT '[]',
    conflict_flags JSONB NOT NULL DEFAULT '[]',
    is_demo BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_leads_user_score ON leads(user_id, lead_score DESC);
CREATE INDEX IF NOT EXISTS idx_leads_search ON leads(search_id);

CREATE TABLE IF NOT EXISTS lead_sources (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    source_type VARCHAR(100) NOT NULL,
    source_name VARCHAR(255) NOT NULL DEFAULT 'Public Web Source',
    source_url VARCHAR(1000) NOT NULL,
    extracted_fields JSONB NOT NULL DEFAULT '[]',
    verification_status VARCHAR(50) NOT NULL DEFAULT 'Unverified',
    collected_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS saved_leads (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    UNIQUE(user_id, lead_id)
);
