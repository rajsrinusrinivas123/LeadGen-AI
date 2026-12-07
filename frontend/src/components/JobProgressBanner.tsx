import { motion } from 'framer-motion';
import { AlertCircle, CheckCircle2, Info, Loader2 } from 'lucide-react';
import type { SearchJobStatus } from '../types';

interface JobProgressBannerProps {
  job: SearchJobStatus | null;
}

export function JobProgressBanner({ job }: JobProgressBannerProps) {
  if (!job) return null;

  const isRunning = job.job_status === 'Pending' || job.job_status === 'Running';
  const isFailed = job.job_status === 'Failed';
  const isDemo = job.mode === 'demo';

  return (
    <motion.div
      initial={{ opacity: 0, y: -8 }}
      animate={{ opacity: 1, y: 0 }}
      className={`rounded-2xl border p-4 ${
        isFailed
          ? 'border-rose-500/30 bg-rose-500/10'
          : isDemo
            ? 'border-amber-500/30 bg-amber-500/10'
            : 'border-indigo-500/30 bg-indigo-500/10'
      }`}
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          {isRunning ? (
            <Loader2 className="w-5 h-5 text-indigo-500 animate-spin shrink-0" />
          ) : isFailed ? (
            <AlertCircle className="w-5 h-5 text-rose-500 shrink-0" />
          ) : (
            <CheckCircle2 className="w-5 h-5 text-emerald-500 shrink-0" />
          )}
          <div>
            <div className="flex items-center gap-2">
              <span className="text-sm font-semibold">
                Research Job #{job.search_id ?? job.id} — {job.job_status}
              </span>
              <span
                className={`text-[11px] font-semibold px-2 py-0.5 rounded-full ${
                  isDemo
                    ? 'bg-amber-500/20 text-amber-700 dark:text-amber-300'
                    : 'bg-emerald-500/20 text-emerald-700 dark:text-emerald-300'
                }`}
              >
                {isDemo ? 'Demo Sample Mode' : 'Live Public Research'}
              </span>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-300 mt-0.5">{job.status_message}</p>
          </div>
        </div>
        <div className="text-xs font-semibold tabular-nums">{job.progress_percent}%</div>
      </div>

      <div className="mt-3 h-2 w-full rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
        <div
          className={`h-full transition-all duration-300 ${
            isFailed ? 'bg-rose-500' : isDemo ? 'bg-amber-500' : 'bg-indigo-600'
          }`}
          style={{ width: `${Math.min(100, Math.max(4, job.progress_percent))}%` }}
        />
      </div>

      {isDemo && !isRunning && (
        <div className="mt-2.5 flex items-center gap-1.5 text-[11px] text-amber-700 dark:text-amber-300">
          <Info className="w-3.5 h-3.5 shrink-0" />
          <span>
            Live Search API credentials are not configured, so clearly labeled sample records are shown. Real verification, scoring, and source attribution still ran on each record.
          </span>
        </div>
      )}
    </motion.div>
  );
}
