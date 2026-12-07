import type {
  AnalyticsSummary,
  AuthResponse,
  Lead,
  SearchFilters,
  SearchJobStatus,
  User,
} from '../types';

const TOKEN_KEY = 'leadgen_ai_token';

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const res = await fetch(path, { ...options, headers });
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) {
        message = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail);
      }
    } catch {
      // ignore json parse failure
    }
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}

export const authApi = {
  register: (name: string, email: string, password: string) =>
    apiRequest<AuthResponse>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ name, email, password }),
    }),
  login: (email: string, password: string) =>
    apiRequest<AuthResponse>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),
  demoLogin: () =>
    apiRequest<AuthResponse>('/api/auth/demo', {
      method: 'POST',
    }),
  me: () => apiRequest<User>('/api/auth/me'),
};

export const searchApi = {
  createSearch: (filters: SearchFilters) =>
    apiRequest<SearchJobStatus>('/api/search/create', {
      method: 'POST',
      body: JSON.stringify(filters),
    }),
  getJobStatus: (searchId: number) =>
    apiRequest<SearchJobStatus>(`/api/search/jobs/${searchId}`),
  getHistory: () => apiRequest<SearchJobStatus[]>('/api/search/history'),
};

export const leadsApi = {
  list: (params: {
    search_id?: number | null;
    q?: string;
    industry?: string;
    designation?: string;
    location?: string;
    verified_only?: boolean;
    saved_only?: boolean;
    min_score?: number;
    sort_by?: string;
  }) => {
    const sp = new URLSearchParams();
    if (params.search_id) sp.set('search_id', String(params.search_id));
    if (params.q) sp.set('q', params.q);
    if (params.industry) sp.set('industry', params.industry);
    if (params.designation) sp.set('designation', params.designation);
    if (params.location) sp.set('location', params.location);
    if (params.verified_only) sp.set('verified_only', 'true');
    if (params.saved_only) sp.set('saved_only', 'true');
    if (params.min_score && params.min_score > 0) sp.set('min_score', String(params.min_score));
    if (params.sort_by) sp.set('sort_by', params.sort_by);
    const qs = sp.toString();
    return apiRequest<Lead[]>(`/api/leads${qs ? `?${qs}` : ''}`);
  },
  getById: (id: number) => apiRequest<Lead>(`/api/leads/${id}`),
  verify: (leadId: number) =>
    apiRequest<Record<string, unknown>>('/api/leads/verify', {
      method: 'POST',
      body: JSON.stringify({ lead_id: leadId }),
    }),
  rescore: (leadId: number) =>
    apiRequest<Record<string, unknown>>('/api/leads/score', {
      method: 'POST',
      body: JSON.stringify({ lead_id: leadId }),
    }),
  toggleSave: (leadId: number, save: boolean) =>
    apiRequest<{ lead_id: number; is_saved: boolean }>('/api/leads/save', {
      method: 'POST',
      body: JSON.stringify({ lead_id: leadId, save }),
    }),
  remove: (leadId: number) =>
    apiRequest<{ deleted: boolean; lead_id: number }>(`/api/leads/${leadId}`, {
      method: 'DELETE',
    }),
  getAnalytics: () => apiRequest<AnalyticsSummary>('/api/analytics/summary'),
  downloadExport: async (format: 'csv' | 'excel', options: { ids?: number[]; searchId?: number | null }) => {
    const token = getStoredToken();
    const sp = new URLSearchParams();
    if (options.ids && options.ids.length > 0) {
      sp.set('ids', options.ids.join(','));
    } else if (options.searchId) {
      sp.set('search_id', String(options.searchId));
    }
    const qs = sp.toString();
    const url = `/api/export/${format}${qs ? `?${qs}` : ''}`;
    const res = await fetch(url, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) {
      throw new Error(`Export failed (${res.status})`);
    }
    const blob = await res.blob();
    const downloadUrl = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = downloadUrl;
    a.download = format === 'csv' ? 'leadgen_qualified_leads.csv' : 'leadgen_qualified_leads.xlsx';
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(downloadUrl);
  },
};
