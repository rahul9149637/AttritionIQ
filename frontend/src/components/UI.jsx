import React from 'react';
import { AlertTriangle, Inbox } from 'lucide-react';

export function Card({ children, className = '' }) {
  return (
    <div
      className={`rounded-2xl border border-slate-200 dark:border-slate-800/80 bg-white dark:bg-navy-850/80 backdrop-blur-sm shadow-sm ${className}`}
    >
      {children}
    </div>
  );
}

export function StatCard({ title, value, subtitle, icon: Icon, accent = 'indigo' }) {
  const accentStyles = {
    indigo: 'bg-indigo-500/10 text-indigo-500 dark:text-indigo-400',
    violet: 'bg-violet-500/10 text-violet-500 dark:text-violet-400',
    emerald: 'bg-emerald-500/10 text-emerald-500 dark:text-emerald-400',
    amber: 'bg-amber-500/10 text-amber-500 dark:text-amber-400',
    rose: 'bg-rose-500/10 text-rose-500 dark:text-rose-400',
  };

  return (
    <Card className="p-5">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-slate-500 dark:text-slate-400">
            {title}
          </p>
          <p className="mt-2 text-2xl font-semibold text-slate-900 dark:text-white">{value}</p>
          {subtitle && (
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{subtitle}</p>
          )}
        </div>
        {Icon && (
          <div className={`rounded-xl p-2.5 ${accentStyles[accent] || accentStyles.indigo}`}>
            <Icon className="h-5 w-5" />
          </div>
        )}
      </div>
    </Card>
  );
}

export function RiskBadge({ risk }) {
  const map = {
    High: 'bg-rose-500/15 text-rose-600 dark:text-rose-400 border-rose-500/30',
    Medium: 'bg-amber-500/15 text-amber-600 dark:text-amber-400 border-amber-500/30',
    Low: 'bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border-emerald-500/30',
  };
  const cls = map[risk] || 'bg-slate-500/15 text-slate-400 border-slate-500/30';
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${cls}`}>
      {risk || 'N/A'}
    </span>
  );
}

export function SkeletonCard({ rows = 3 }) {
  return (
    <Card className="p-5 animate-pulse">
      <div className="h-4 w-1/3 rounded bg-slate-200 dark:bg-slate-800 mb-4" />
      <div className="space-y-2.5">
        {Array.from({ length: rows }).map((_, i) => (
          <div key={i} className="h-3 rounded bg-slate-200 dark:bg-slate-800/80 w-full" />
        ))}
      </div>
    </Card>
  );
}

export function EmptyState({ title = 'No data found', description = 'Try adjusting your filters or adding new records.' }) {
  return (
    <Card className="p-10 text-center flex flex-col items-center">
      <Inbox className="h-10 w-10 text-slate-400 mb-3" />
      <h3 className="text-sm font-medium text-slate-900 dark:text-white">{title}</h3>
      <p className="mt-1 text-xs text-slate-500 dark:text-slate-400 max-w-sm">{description}</p>
    </Card>
  );
}

export function ErrorState({ message = 'Failed to load data.', onRetry }) {
  return (
    <Card className="p-6 border-rose-500/30 flex flex-col sm:flex-row items-center justify-between gap-4">
      <div className="flex items-center gap-3">
        <AlertTriangle className="h-6 w-6 text-rose-500 shrink-0" />
        <div>
          <h3 className="text-sm font-medium text-slate-900 dark:text-white">Something went wrong</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400">{message}</p>
        </div>
      </div>
      {onRetry && (
        <button
          onClick={onRetry}
          className="rounded-lg bg-indigo-600 px-3.5 py-2 text-xs font-medium text-white hover:bg-indigo-500 transition"
        >
          Retry
        </button>
      )}
    </Card>
  );
}

export function ConfirmDialog({ open, title, message, onConfirm, onCancel, confirmLabel = 'Delete' }) {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
      <Card className="max-w-md w-full p-6">
        <h3 className="text-base font-semibold text-slate-900 dark:text-white">{title}</h3>
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">{message}</p>
        <div className="mt-5 flex justify-end gap-2.5">
          <button
            onClick={onCancel}
            className="rounded-lg border border-slate-300 dark:border-slate-700 px-4 py-2 text-xs font-medium text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            Cancel
          </button>
          <button
            onClick={onConfirm}
            className="rounded-lg bg-rose-600 px-4 py-2 text-xs font-medium text-white hover:bg-rose-500"
          >
            {confirmLabel}
          </button>
        </div>
      </Card>
    </div>
  );
}
