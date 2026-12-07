import { useEffect, useRef, useState } from 'react';
import {
  AlertTriangle,
  Building2,
  CheckCircle2,
  ExternalLink,
  Mail,
  Phone,
  RefreshCw,
  ShieldCheck,
  X,
} from 'lucide-react';
import type { Lead } from '../types';

interface LeadEvidenceDialogProps {
  lead: Lead | null;
  onClose: () => void;
  onVerifyLead: (leadId: number) => Promise<void>;
}

const DIMENSION_LABELS: Record<string, string> = {
  industry_match: 'Industry Match',
  designation_match: 'Job Designation Match',
  location_match: 'Location Match',
  company_relevance: 'Company Relevance',
  contact_quality: 'Contact Info Quality',
  source_reliability: 'Source Reliability',
};

export function LeadEvidenceDialog({ lead, onClose, onVerifyLead }: LeadEvidenceDialogProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [verifying, setVerifying] = useState(false);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;

    if (lead && !dialog.open) {
      dialog.showModal();
    } else if (!lead && dialog.open) {
      dialog.close();
    }
  }, [lead]);

  // Fallback light-dismiss for browsers without native closedby="any"
  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    let pressedOutside = false;

    const isOutside = (e: PointerEvent) => {
      const r = dialog.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };

    const onDown = (e: PointerEvent) => {
      pressedOutside = isOutside(e);
    };
    const onUp = (e: PointerEvent) => {
      if (pressedOutside && isOutside(e)) {
        dialog.close();
      }
    };
    const onCloseEvent = () => {
      dialog.returnValue = '';
      onClose();
    };

    dialog.addEventListener('pointerdown', onDown);
    dialog.addEventListener('pointerup', onUp);
    dialog.addEventListener('close', onCloseEvent);
    return () => {
      dialog.removeEventListener('pointerdown', onDown);
      dialog.removeEventListener('pointerup', onUp);
      dialog.removeEventListener('close', onCloseEvent);
    };
  }, [onClose]);

  const handleReverify = async () => {
    if (!lead) return;
    setVerifying(true);
    try {
      await onVerifyLead(lead.id);
    } finally {
      setVerifying(false);
    }
  };

  const breakdown = lead?.score_breakdown?.breakdown;

  return (
    <dialog
      ref={dialogRef}
      closedby="any"
      aria-labelledby="lead-evidence-title"
      className="m-auto w-[min(920px,94vw)] max-h-[88vh] rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 shadow-2xl p-0 overflow-hidden"
    >
      {lead && (
        <div className="flex flex-col max-h-[88vh]">
          {/* Header */}
          <div className="px-6 py-4 border-b border-slate-200 dark:border-slate-800 flex items-start justify-between gap-4">
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <h1 id="lead-evidence-title" className="text-xl font-bold">
                  {lead.full_name}
                </h1>
                <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-500/15 text-indigo-600 dark:text-indigo-300">
                  {lead.lead_score}/100 · {lead.lead_status}
                </span>
                {lead.is_demo && (
                  <span className="px-2 py-0.5 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-700 dark:text-amber-300">
                    Demo Sample Record
                  </span>
                )}
              </div>
              <p className="text-sm text-slate-500 dark:text-slate-400 mt-0.5">
                {lead.designation} at <span className="font-medium text-slate-700 dark:text-slate-200">{lead.company.company_name}</span> · {lead.company.location}
              </p>
            </div>

            <button
              type="button"
              autoFocus
              onClick={() => dialogRef.current?.close()}
              aria-label="Close lead evidence dialog"
              className="p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800 cursor-pointer"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Scrollable content */}
          <div className="p-6 overflow-y-auto space-y-6 text-sm">
            {/* Conflict warning */}
            {lead.conflict_flags && lead.conflict_flags.length > 0 && (
              <div className="rounded-xl border border-amber-500/40 bg-amber-500/10 p-4 flex items-start gap-3">
                <AlertTriangle className="w-5 h-5 text-amber-500 shrink-0 mt-0.5" />
                <div>
                  <div className="font-semibold text-amber-700 dark:text-amber-300">
                    Source Disagreement Flagged for Manual Review
                  </div>
                  <ul className="list-disc list-inside text-xs mt-1 space-y-0.5 text-amber-700 dark:text-amber-200">
                    {lead.conflict_flags.map((c, idx) => (
                      <li key={idx}>{c}</li>
                    ))}
                  </ul>
                </div>
              </div>
            )}

            {/* Contact & Company Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="rounded-xl border border-slate-200 dark:border-slate-800 p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <h2 className="font-semibold flex items-center gap-2">
                    <ShieldCheck className="w-4 h-4 text-indigo-500" /> Contact Verification
                  </h2>
                  <button
                    type="button"
                    disabled={verifying}
                    onClick={handleReverify}
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-xs font-medium cursor-pointer"
                  >
                    <RefreshCw className={`w-3.5 h-3.5 ${verifying ? 'animate-spin' : ''}`} />
                    Re-verify
                  </button>
                </div>

                <div className="space-y-2 text-xs">
                  <div className="flex items-center justify-between gap-2">
                    <span className="flex items-center gap-1.5 text-slate-500">
                      <Mail className="w-3.5 h-3.5" /> Email:
                    </span>
                    <span className="font-medium">{lead.email}</span>
                    <span className="px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 font-semibold">
                      {lead.email_status}
                    </span>
                  </div>
                  <div className="flex items-center justify-between gap-2">
                    <span className="flex items-center gap-1.5 text-slate-500">
                      <Phone className="w-3.5 h-3.5" /> Phone:
                    </span>
                    <span className="font-medium">{lead.phone}</span>
                    <span className="px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 font-semibold">
                      {lead.phone_status}
                    </span>
                  </div>
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-slate-500">LinkedIn Profile:</span>
                    {lead.linkedin_url !== 'Not Available' ? (
                      <a
                        href={lead.linkedin_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-indigo-500 hover:underline truncate max-w-[260px]"
                      >
                        {lead.linkedin_url} <ExternalLink className="w-3 h-3 shrink-0" />
                      </a>
                    ) : (
                      <span className="italic text-slate-400">Not Available</span>
                    )}
                  </div>
                </div>
              </div>

              <div className="rounded-xl border border-slate-200 dark:border-slate-800 p-4 space-y-2">
                <h2 className="font-semibold flex items-center gap-2">
                  <Building2 className="w-4 h-4 text-indigo-500" /> Company Profile
                </h2>
                <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                  {lead.company.description || 'No business description extracted.'}
                </p>
                <div className="grid grid-cols-2 gap-2 pt-2 text-xs text-slate-500 dark:text-slate-400">
                  <div>Industry: <strong className="text-slate-800 dark:text-slate-200">{lead.company.industry}</strong></div>
                  <div>Headcount: <strong className="text-slate-800 dark:text-slate-200">{lead.company.employee_count || 'Not Available'}</strong></div>
                  <div>Type: <strong className="text-slate-800 dark:text-slate-200">{lead.company.company_type || 'Not Available'}</strong></div>
                  <div>
                    Website:{' '}
                    {lead.company.website && lead.company.website !== 'Not Available' ? (
                      <a href={lead.company.website} target="_blank" rel="noreferrer" className="text-indigo-500 hover:underline">
                        Visit
                      </a>
                    ) : (
                      'Not Available'
                    )}
                  </div>
                </div>
              </div>
            </div>

            {/* AI Qualification Summary */}
            {lead.ai_summary && (
              <div className="rounded-xl border border-indigo-500/20 bg-indigo-500/5 p-4">
                <div className="text-xs font-semibold uppercase tracking-wider text-indigo-600 dark:text-indigo-400 mb-1">
                  AI Evaluation Summary
                </div>
                <p className="text-xs text-slate-700 dark:text-slate-200 leading-relaxed">{lead.ai_summary}</p>
              </div>
            )}

            {/* Explainable 100-pt Scoring Breakdown */}
            {breakdown && (
              <div className="rounded-xl border border-slate-200 dark:border-slate-800 p-4 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 className="font-semibold">Explainable Lead Score Breakdown</h2>
                  <span className="text-xs text-slate-500">
                    {lead.score_breakdown.intent_disclaimer}
                  </span>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                  {Object.entries(breakdown).map(([key, dim]) => {
                    const pct = Math.round((dim.score / dim.max) * 100);
                    return (
                      <div key={key} className="rounded-lg bg-slate-50 dark:bg-slate-950 p-3 border border-slate-200 dark:border-slate-800">
                        <div className="flex items-center justify-between text-xs font-medium mb-1.5">
                          <span>{DIMENSION_LABELS[key] || key}</span>
                          <span className="font-bold tabular-nums">{dim.score}/{dim.max}</span>
                        </div>
                        <div className="h-1.5 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
                          <div className="h-full bg-indigo-600" style={{ width: `${pct}%` }} />
                        </div>
                      </div>
                    );
                  })}
                </div>

                {lead.score_breakdown.reasons?.length > 0 && (
                  <ul className="text-xs text-slate-600 dark:text-slate-300 space-y-1 pt-1">
                    {lead.score_breakdown.reasons.map((r, i) => (
                      <li key={i} className="flex items-center gap-1.5">
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                        <span>{r}</span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            )}

            {/* Source Attribution Table */}
            <div className="rounded-xl border border-slate-200 dark:border-slate-800 overflow-hidden">
              <div className="px-4 py-3 bg-slate-50 dark:bg-slate-800/60 border-b border-slate-200 dark:border-slate-800 font-semibold text-xs uppercase tracking-wider">
                Source Attribution & Evidence ({lead.sources.length})
              </div>
              <div className="divide-y divide-slate-200 dark:divide-slate-800">
                {lead.sources.map((src) => (
                  <div key={src.id} className="p-4 flex flex-wrap items-center justify-between gap-3 text-xs">
                    <div className="space-y-1">
                      <div className="font-semibold">
                        {src.source_type} — <span className="font-normal text-slate-500">{src.source_name}</span>
                      </div>
                      <a
                        href={src.source_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-indigo-600 dark:text-indigo-400 hover:underline break-all"
                      >
                        {src.source_url} <ExternalLink className="w-3 h-3 shrink-0" />
                      </a>
                      <div className="text-slate-500">
                        Fields: {src.extracted_fields.join(', ')} · Collected: {new Date(src.collected_at).toLocaleString()}
                      </div>
                    </div>
                    <span className="px-2.5 py-1 rounded-full bg-slate-100 dark:bg-slate-800 font-semibold">
                      {src.verification_status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </dialog>
  );
}
