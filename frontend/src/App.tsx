import { useCallback, useEffect, useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import { AuthPage } from './components/AuthPage';
import { Sidebar, type NavTab } from './components/Sidebar';
import { SearchFiltersPanel } from './components/SearchFiltersPanel';
import { JobProgressBanner } from './components/JobProgressBanner';
import { LeadsTable } from './components/LeadsTable';
import { LeadEvidenceDialog } from './components/LeadEvidenceDialog';
import { AnalyticsDashboard } from './components/AnalyticsDashboard';
import { SearchHistoryView } from './components/SearchHistoryView';
import { leadsApi, searchApi } from './services/api';
import type { AnalyticsSummary, Lead, SearchFilters, SearchJobStatus } from './types';

function DashboardShell() {
  const { user, loading: authLoading } = useAuth();
  const [activeTab, setActiveTab] = useState<NavTab>('discover');
  const [leads, setLeads] = useState<Lead[]>([]);
  const [leadsLoading, setLeadsLoading] = useState(false);
  const [activeJob, setActiveJob] = useState<SearchJobStatus | null>(null);
  const [submittingSearch, setSubmittingSearch] = useState(false);
  const [inspectedLead, setInspectedLead] = useState<Lead | null>(null);
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [analyticsLoading, setAnalyticsLoading] = useState(false);
  const [history, setHistory] = useState<SearchJobStatus[]>([]);
  const [activeSearchFilterId, setActiveSearchFilterId] = useState<number | null>(null);
  const [toastError, setToastError] = useState<string | null>(null);

  const loadLeads = useCallback(
    async (opts?: { searchId?: number | null; savedOnly?: boolean }) => {
      setLeadsLoading(true);
      try {
        const rows = await leadsApi.list({
          search_id: opts?.searchId ?? undefined,
          saved_only: opts?.savedOnly ?? false,
        });
        setLeads(rows);
      } catch (err) {
        setToastError(err instanceof Error ? err.message : 'Failed to load leads.');
      } finally {
        setLeadsLoading(false);
      }
    },
    []
  );

  const loadAnalytics = useCallback(async () => {
    setAnalyticsLoading(true);
    try {
      const data = await leadsApi.getAnalytics();
      setAnalytics(data);
    } catch (err) {
      setToastError(err instanceof Error ? err.message : 'Failed to load analytics.');
    } finally {
      setAnalyticsLoading(false);
    }
  }, []);

  const loadHistory = useCallback(async () => {
    try {
      const data = await searchApi.getHistory();
      setHistory(data);
    } catch {
      // non-fatal
    }
  }, []);

  useEffect(() => {
    if (!user) return;
    loadLeads();
    loadAnalytics();
    loadHistory();
  }, [user, loadLeads, loadAnalytics, loadHistory]);

  // Poll active async research job
  useEffect(() => {
    if (!activeJob) return;
    const jobId = activeJob.search_id ?? activeJob.id;
    if (!jobId) return;
    if (activeJob.job_status === 'Completed' || activeJob.job_status === 'Failed') return;

    const timer = window.setInterval(async () => {
      try {
        const updated = await searchApi.getJobStatus(jobId);
        setActiveJob(updated);
        if (updated.job_status === 'Completed' || updated.job_status === 'Failed') {
          window.clearInterval(timer);
          await loadLeads({ searchId: jobId });
          await loadAnalytics();
          await loadHistory();
        }
      } catch {
        window.clearInterval(timer);
      }
    }, 900);

    return () => window.clearInterval(timer);
  }, [activeJob, loadLeads, loadAnalytics, loadHistory]);

  if (authLoading) {
    return (
      <div className="min-h-screen bg-slate-950 text-slate-200 flex items-center justify-center text-sm">
        Initializing LeadGen AI workspace...
      </div>
    );
  }

  if (!user) {
    return <AuthPage />;
  }

  const handleFindLeads = async (filters: SearchFilters) => {
    setToastError(null);
    setSubmittingSearch(true);
    try {
      const job = await searchApi.createSearch(filters);
      setActiveSearchFilterId(job.search_id ?? job.id ?? null);
      setActiveJob(job);
    } catch (err) {
      setToastError(err instanceof Error ? err.message : 'Could not start lead discovery.');
    } finally {
      setSubmittingSearch(false);
    }
  };

  const handleToggleSave = async (lead: Lead) => {
    try {
      const res = await leadsApi.toggleSave(lead.id, !lead.is_saved);
      setLeads((prev) =>
        prev.map((item) => (item.id === lead.id ? { ...item, is_saved: res.is_saved } : item))
      );
      if (inspectedLead?.id === lead.id) {
        setInspectedLead({ ...inspectedLead, is_saved: res.is_saved });
      }
    } catch (err) {
      setToastError(err instanceof Error ? err.message : 'Failed to update saved state.');
    }
  };

  const handleDeleteLead = async (leadId: number) => {
    try {
      await leadsApi.remove(leadId);
      setLeads((prev) => prev.filter((item) => item.id !== leadId));
      if (inspectedLead?.id === leadId) setInspectedLead(null);
      loadAnalytics();
    } catch (err) {
      setToastError(err instanceof Error ? err.message : 'Failed to delete lead.');
    }
  };

  const handleVerifyLead = async (leadId: number) => {
    try {
      await leadsApi.verify(leadId);
      const refreshed = await leadsApi.getById(leadId);
      setLeads((prev) => prev.map((item) => (item.id === leadId ? refreshed : item)));
      setInspectedLead(refreshed);
    } catch (err) {
      setToastError(err instanceof Error ? err.message : 'Verification failed.');
    }
  };

  const handleExport = async (format: 'csv' | 'excel', selectedIds?: number[]) => {
    try {
      await leadsApi.downloadExport(format, {
        ids: selectedIds,
        searchId: activeSearchFilterId,
      });
    } catch (err) {
      setToastError(err instanceof Error ? err.message : 'Export failed.');
    }
  };

  const handleTabChange = (tab: NavTab) => {
    setActiveTab(tab);
    if (tab === 'saved') {
      setActiveSearchFilterId(null);
      loadLeads({ savedOnly: true });
    } else if (tab === 'leads') {
      setActiveSearchFilterId(null);
      loadLeads();
    } else if (tab === 'analytics') {
      loadAnalytics();
    } else if (tab === 'history') {
      loadHistory();
    }
  };

  const savedCount = leads.filter((l) => l.is_saved).length;

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 flex flex-col lg:flex-row">
      <Sidebar
        activeTab={activeTab}
        onSelectTab={handleTabChange}
        leadCount={leads.length}
        savedCount={savedCount}
      />

      <main className="flex-1 min-w-0 p-4 sm:p-6 lg:p-8 space-y-6">
        {toastError && (
          <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-600 dark:text-rose-300 flex items-center justify-between">
            <span>{toastError}</span>
            <button type="button" onClick={() => setToastError(null)} className="text-xs font-semibold underline cursor-pointer">
              Dismiss
            </button>
          </div>
        )}

        {activeTab === 'discover' && (
          <div className="space-y-6">
            <SearchFiltersPanel onSubmit={handleFindLeads} submitting={submittingSearch} />
            <JobProgressBanner job={activeJob} />
            <LeadsTable
              leads={leads}
              loading={leadsLoading}
              onInspectLead={setInspectedLead}
              onToggleSave={handleToggleSave}
              onDeleteLead={handleDeleteLead}
              onExport={handleExport}
              title={activeSearchFilterId ? `Discovered Leads (Job #${activeSearchFilterId})` : 'Discovered B2B Leads'}
            />
          </div>
        )}

        {activeTab === 'leads' && (
          <LeadsTable
            leads={leads}
            loading={leadsLoading}
            onInspectLead={setInspectedLead}
            onToggleSave={handleToggleSave}
            onDeleteLead={handleDeleteLead}
            onExport={handleExport}
            title="All Qualified Leads"
          />
        )}

        {activeTab === 'saved' && (
          <LeadsTable
            leads={leads.filter((l) => l.is_saved)}
            loading={leadsLoading}
            onInspectLead={setInspectedLead}
            onToggleSave={handleToggleSave}
            onDeleteLead={handleDeleteLead}
            onExport={handleExport}
            title="Saved / Bookmarked Leads"
          />
        )}

        {activeTab === 'analytics' && (
          <AnalyticsDashboard analytics={analytics} loading={analyticsLoading} />
        )}

        {activeTab === 'history' && (
          <SearchHistoryView
            history={history}
            onLoadSearchLeads={(sid) => {
              setActiveSearchFilterId(sid);
              setActiveTab('discover');
              loadLeads({ searchId: sid });
            }}
          />
        )}
      </main>

      <LeadEvidenceDialog
        lead={inspectedLead}
        onClose={() => setInspectedLead(null)}
        onVerifyLead={handleVerifyLead}
      />
    </div>
  );
}

export function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <DashboardShell />
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;
