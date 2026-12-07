export interface User {
  id: number;
  name: string;
  email: string;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface SearchFilters {
  industry: string;
  target_roles: string[];
  country?: string;
  state?: string;
  city?: string;
  custom_location?: string;
  location?: string;
  company_size?: string;
  employee_count?: string;
  company_website?: string;
  company_type?: string;
  years_in_business?: number | null;
  email_available: boolean;
  phone_available: boolean;
  linkedin_available: boolean;
  verified_only: boolean;
  min_lead_score: number;
  research_mode: 'auto' | 'live' | 'demo';
}

export interface SearchJobStatus {
  id?: number;
  search_id?: number;
  industry?: string;
  target_roles?: string[];
  location?: string;
  company_size?: string | null;
  job_status: 'Pending' | 'Running' | 'Completed' | 'Failed';
  progress_percent: number;
  status_message: string;
  mode: 'live' | 'demo';
  error_message?: string | null;
  lead_count?: number;
  created_at: string;
  completed_at?: string | null;
}

export interface LeadSource {
  id: number;
  source_type: string;
  source_name: string;
  source_url: string;
  extracted_fields: string[];
  verification_status: string;
  collected_at: string;
}

export interface Company {
  id: number;
  company_name: string;
  industry: string;
  description: string | null;
  website: string | null;
  location: string | null;
  employee_count: string | null;
  company_type: string | null;
  years_in_business: number | null;
}

export interface ScoreDimension {
  score: number;
  max: number;
}

export interface ScoreBreakdown {
  total_score: number;
  lead_status: string;
  breakdown: {
    industry_match: ScoreDimension;
    designation_match: ScoreDimension;
    location_match: ScoreDimension;
    company_relevance: ScoreDimension;
    contact_quality: ScoreDimension;
    source_reliability: ScoreDimension;
  };
  reasons: string[];
  missing_fields: string[];
  intent_disclaimer: string;
}

export interface Lead {
  id: number;
  search_id: number | null;
  full_name: string;
  designation: string;
  email: string;
  phone: string;
  linkedin_url: string;
  email_status: string;
  phone_status: string;
  lead_score: number;
  lead_status: string;
  verification_status: string;
  score_breakdown: ScoreBreakdown;
  ai_summary: string | null;
  missing_fields: string[];
  conflict_flags: string[];
  is_demo: boolean;
  is_saved: boolean;
  created_at: string;
  company: Company;
  sources: LeadSource[];
}

export interface AnalyticsSummary {
  kpis: {
    total_leads: number;
    qualified_leads: number;
    high_quality_leads: number;
    verified_emails: number;
    available_phones: number;
    companies_discovered: number;
    saved_leads: number;
  };
  industry_distribution: { name: string; value: number }[];
  designation_distribution: { name: string; value: number }[];
  quality_distribution: { name: string; value: number }[];
  recent_searches: {
    id: number;
    industry: string;
    location: string;
    target_roles: string[];
    job_status: string;
    mode: string;
    created_at: string;
  }[];
}
