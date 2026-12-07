import { useMemo, useState } from 'react';
import {
  ArrowUpDown,
  Bookmark,
  CheckCircle2,
  Download,
  ExternalLink,
  Eye,
  FileSpreadsheet,
  Search,
  Trash2,
} from 'lucide-react';
import type { Lead } from '../types';

interface LeadsTableProps {
  leads: Lead[];
  loading: boolean;
  onInspectLead: (lead: Lead) => void;
  onToggleSave: (lead: Lead) => Promise<void>;
  onDeleteLead: (leadId: number) => Promise<void>;
  onExport: (format: 'csv' | 'excel', selectedIds?: number[]) => Promise<void>;
  title?: string;
}

function VerificationBadge({ status }: { status: string }) {
  const styles =
    status === 'Verified'
      ? 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border-emerald-500/30'
      : status === 'Deliverability Check Passed'
        ? 'bg-sky-500/15 text-sky-700 dark:text-sky-300 border-sky-500/30'
        : status === 'Unverified'
          ? 'bg-amber-500/15 text-amber-700 dark:text-amber-300 border-amber-500/30'
          : status === 'Invalid'
            ? 'bg-rose-500/15 text-rose-700 dark:text-rose-300 border-rose-500/30'
            : 'bg-slate-500/15 text-slate-600 dark:text-slate-400 border-slate-500/30';

  return (
    <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-semibold border ${styles}`}>
      {status === 'Verified' && <CheckCircle2 className="w-3 h-3" />}
      {status}
    </span>
  );
}

function ScoreBadge({ score }: { score: number }) {
  const color =
    score >= 80
      ? 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border-emerald-500/30'
      : score >= 60
        ? 'bg-indigo-500/15 text-indigo-700 dark:text-indigo-300 border-indigo-500/30'
        : score >= 40
          ? 'bg-amber-500/15 text-amber-700 dark:text-amber-300 border-amber-500/30'
          : 'bg-rose-500/15 text-rose-700 dark:text-rose-300 border-rose-500/30';

  return (
    <span className={`inline-flex items-center px-2.5 py-1 rounded-lg text-xs font-bold border tabular-nums ${color}`}>
      {score}/100
    </span>
  );
}

export function LeadsTable({
  leads,
  loading,
  onInspectLead,
  onToggleSave,
  onDeleteLead,
  onExport,
  title = 'Qualified B2B Leads',
}: LeadsTableProps) {
  const [searchText, setSearchText] = useState('');
  const [industryFilter, setIndustryFilter] = useState('');
  const [designationFilter, setDesignationFilter] = useState('');
  const [locationFilter, setLocationFilter] = useState('');
  const [verifiedOnly, setVerifiedOnly] = useState(false);
  const [sortDesc, setSortDesc] = useState(true);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);

  const filteredLeads = useMemo(() => {
    const q = searchText.trim().toLowerCase();
    return leads
      .filter((l) => {
        if (q) {
          const match =
            l.full_name.toLowerCase().includes(q) ||
            l.company.company_name.toLowerCase().includes(q) ||
            l.designation.toLowerCase().includes(q);
          if (!match) return false;
        }
        if (industryFilter && !l.company.industry.toLowerCase().includes(industryFilter.toLowerCase())) {
          return false;
        }
        if (designationFilter && !l.designation.toLowerCase().includes(designationFilter.toLowerCase())) {
          return false;
        }
        if (locationFilter && !(l.company.location || '').toLowerCase().includes(locationFilter.toLowerCase())) {
          return false;
        }
        if (verifiedOnly && !['Verified', 'Deliverability Check Passed'].includes(l.verification_status)) {
          return false;
        }
        return true;
      })
      .sort((a, b) => (sortDesc ? b.lead_score - a.lead_score : a.lead_score - b.lead_score));
  }, [leads, searchText, industryFilter, designationFilter, locationFilter, verifiedOnly, sortDesc]);

  const toggleSelectAll = () => {
    if (selectedIds.length === filteredLeads.length) {
      setSelectedIds([]);
    } else {
      setSelectedIds(filteredLeads.map((l) => l.id));
    }
  };

  const toggleOne = (id: number) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  return (
    <section className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl shadow-sm overflow-hidden">
      {/* Toolbar */}
      <div className="p-4 sm:p-5 border-b border-slate-200 dark:border-slate-800 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 id="leads-table-heading" className="text-base font-bold">
              {title} ({filteredLeads.length})
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Click any lead row or Evidence button to inspect source URLs, verification details, and score breakdown.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {selectedIds.length > 0 && (
              <>
                <button
                  type="button"
                  onClick={() => onExport('csv', selectedIds)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-indigo-500/40 bg-indigo-500/10 text-indigo-600 dark:text-indigo-300 text-xs font-semibold cursor-pointer"
                >
                  <Download className="w-3.5 h-3.5" /> Export Selected CSV ({selectedIds.length})
                </button>
                <button
                  type="button"
                  onClick={() => onExport('excel', selectedIds)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-emerald-500/40 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 text-xs font-semibold cursor-pointer"
                >
                  <FileSpreadsheet className="w-3.5 h-3.5" /> Export Selected Excel
                </button>
              </>
            )}

            <button
              type="button"
              onClick={() => onExport('csv')}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 text-xs font-semibold cursor-pointer"
            >
              <Download className="w-3.5 h-3.5" /> CSV
            </button>
            <button
              type="button"
              onClick={() => onExport('excel')}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold cursor-pointer"
            >
              <FileSpreadsheet className="w-3.5 h-3.5" /> Export Excel (.xlsx)
            </button>
          </div>
        </div>

        {/* Inline table filters */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-2.5">
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="search"
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
              placeholder="Search name or company..."
              aria-label="Search name or company"
              className="w-full pl-8 pr-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-xs"
            />
          </div>
          <input
            type="text"
            value={designationFilter}
            onChange={(e) => setDesignationFilter(e.target.value)}
            placeholder="Filter designation..."
            aria-label="Filter designation"
            className="w-full px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-xs"
          />
          <input
            type="text"
            value={industryFilter}
            onChange={(e) => setIndustryFilter(e.target.value)}
            placeholder="Filter industry..."
            aria-label="Filter industry"
            className="w-full px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-xs"
          />
          <input
            type="text"
            value={locationFilter}
            onChange={(e) => setLocationFilter(e.target.value)}
            placeholder="Filter location..."
            aria-label="Filter location"
            className="w-full px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-xs"
          />
          <div className="flex items-center justify-between gap-2">
            <label className="inline-flex items-center gap-1.5 text-xs cursor-pointer">
              <input
                type="checkbox"
                checked={verifiedOnly}
                onChange={(e) => setVerifiedOnly(e.target.checked)}
                className="rounded border-slate-300 text-indigo-600"
              />
              <span>Verified/Checked</span>
            </label>
            <button
              type="button"
              onClick={() => setSortDesc((s) => !s)}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg border border-slate-300 dark:border-slate-700 text-xs font-medium cursor-pointer"
            >
              <ArrowUpDown className="w-3 h-3" /> {sortDesc ? 'Score ↓' : 'Score ↑'}
            </button>
          </div>
        </div>
      </div>

      {/* Accessible scrollable table wrapper */}
      <div
        tabIndex={0}
        role="region"
        aria-labelledby="leads-table-heading"
        className="table-wrapper max-h-[600px]"
      >
        <table className="w-full text-left border-collapse text-xs">
          <thead className="sticky top-0 z-10 bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 uppercase tracking-wider text-[11px]">
            <tr>
              <th className="p-3 w-8">
                <input
                  type="checkbox"
                  aria-label="Select all leads"
                  checked={filteredLeads.length > 0 && selectedIds.length === filteredLeads.length}
                  onChange={toggleSelectAll}
                />
              </th>
              <th className="p-3 font-semibold">Name</th>
              <th className="p-3 font-semibold">Designation</th>
              <th className="p-3 font-semibold">Company</th>
              <th className="p-3 font-semibold">Industry</th>
              <th className="p-3 font-semibold">Location</th>
              <th className="p-3 font-semibold">Email</th>
              <th className="p-3 font-semibold">Phone</th>
              <th className="p-3 font-semibold">LinkedIn / Web</th>
              <th className="p-3 font-semibold">Lead Score</th>
              <th className="p-3 font-semibold">Verification</th>
              <th className="p-3 font-semibold">Source</th>
              <th className="p-3 font-semibold text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
            {loading ? (
              <tr>
                <td colSpan={13} className="p-8 text-center text-slate-500">
                  Loading leads...
                </td>
              </tr>
            ) : filteredLeads.length === 0 ? (
              <tr>
                <td colSpan={13} className="p-10 text-center text-slate-500 dark:text-slate-400">
                  No matching leads found yet. Use "Find Leads" to discover and qualify B2B prospects.
                </td>
              </tr>
            ) : (
              filteredLeads.map((lead) => (
                <tr
                  key={lead.id}
                  className="hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors"
                >
                  <td className="p-3">
                    <input
                      type="checkbox"
                      aria-label={`Select ${lead.full_name}`}
                      checked={selectedIds.includes(lead.id)}
                      onChange={() => toggleOne(lead.id)}
                    />
                  </td>
                  <th scope="row" className="p-3 font-semibold text-slate-900 dark:text-white whitespace-nowrap">
                    <button
                      type="button"
                      onClick={() => onInspectLead(lead)}
                      className="text-left hover:text-indigo-500 transition-colors cursor-pointer"
                    >
                      <div>{lead.full_name}</div>
                      {lead.is_demo && (
                        <span className="inline-block mt-0.5 text-[10px] px-1.5 py-0.2 rounded bg-amber-500/15 text-amber-600 dark:text-amber-300 font-medium">
                          Demo Sample
                        </span>
                      )}
                    </button>
                  </th>
                  <td className="p-3 whitespace-nowrap">{lead.designation}</td>
                  <td className="p-3 font-medium whitespace-nowrap">{lead.company.company_name}</td>
                  <td className="p-3 whitespace-nowrap">{lead.company.industry}</td>
                  <td className="p-3 whitespace-nowrap text-slate-500 dark:text-slate-400">
                    {lead.company.location || 'Not Available'}
                  </td>
                  <td className="p-3 whitespace-nowrap">
                    <span className={lead.email === 'Not Available' ? 'text-slate-400 italic' : ''}>
                      {lead.email}
                    </span>
                  </td>
                  <td className="p-3 whitespace-nowrap">
                    <span className={lead.phone === 'Not Available' ? 'text-slate-400 italic' : ''}>
                      {lead.phone}
                    </span>
                  </td>
                  <td className="p-3 whitespace-nowrap">
                    <div className="flex items-center gap-2">
                      {lead.linkedin_url !== 'Not Available' ? (
                        <a
                          href={lead.linkedin_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 text-indigo-600 dark:text-indigo-400 hover:underline"
                        >
                          LinkedIn <ExternalLink className="w-3 h-3" />
                        </a>
                      ) : (
                        <span className="text-slate-400 italic">No LinkedIn</span>
                      )}
                      {lead.company.website && lead.company.website !== 'Not Available' && (
                        <a
                          href={lead.company.website}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 text-slate-600 dark:text-slate-300 hover:underline"
                        >
                          Site <ExternalLink className="w-3 h-3" />
                        </a>
                      )}
                    </div>
                  </td>
                  <td className="p-3 whitespace-nowrap">
                    <ScoreBadge score={lead.lead_score} />
                  </td>
                  <td className="p-3 whitespace-nowrap">
                    <VerificationBadge status={lead.verification_status} />
                  </td>
                  <td className="p-3 whitespace-nowrap text-slate-500 dark:text-slate-400">
                    {lead.sources[0]?.source_type || 'Public Web'} ({lead.sources.length})
                  </td>
                  <td className="p-3 whitespace-nowrap text-right">
                    <div className="inline-flex items-center gap-1">
                      <button
                        type="button"
                        onClick={() => onInspectLead(lead)}
                        title="Inspect evidence & score"
                        className="p-1.5 rounded-lg hover:bg-indigo-500/10 text-indigo-600 dark:text-indigo-400 cursor-pointer"
                      >
                        <Eye className="w-4 h-4" />
                      </button>
                      <button
                        type="button"
                        onClick={() => onToggleSave(lead)}
                        title={lead.is_saved ? 'Remove bookmark' : 'Save lead'}
                        className={`p-1.5 rounded-lg hover:bg-amber-500/10 cursor-pointer ${
                          lead.is_saved ? 'text-amber-500' : 'text-slate-400'
                        }`}
                      >
                        <Bookmark className="w-4 h-4" fill={lead.is_saved ? 'currentColor' : 'none'} />
                      </button>
                      <button
                        type="button"
                        onClick={() => onDeleteLead(lead.id)}
                        title="Delete lead"
                        className="p-1.5 rounded-lg hover:bg-rose-500/10 text-rose-500 cursor-pointer"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
