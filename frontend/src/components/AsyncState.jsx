import { AlertCircle, LoaderCircle, RefreshCw } from 'lucide-react'

export function LoadingState({ label = 'Loading data…' }) {
  return (
    <div className="flex min-h-44 flex-col items-center justify-center gap-3 rounded-2xl border border-white/8 bg-white/[0.02] text-sm text-zinc-400" role="status">
      <LoaderCircle className="animate-spin text-red-500" size={22} />
      <span>{label}</span>
    </div>
  )
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="flex min-h-44 flex-col items-center justify-center gap-3 rounded-2xl border border-red-500/20 bg-red-500/[0.04] px-5 text-center" role="alert">
      <AlertCircle className="text-red-400" size={22} />
      <p className="max-w-xl text-sm leading-6 text-red-100">{message}</p>
      {onRetry && (
        <button type="button" onClick={onRetry} className="inline-flex items-center gap-2 rounded-lg border border-red-500/25 px-3 py-2 text-xs font-semibold text-red-200 transition hover:bg-red-500/10">
          <RefreshCw size={14} /> Try again
        </button>
      )}
    </div>
  )
}

export function EmptyState({ children = 'There is no data to display.' }) {
  return (
    <div className="flex min-h-44 items-center justify-center rounded-2xl border border-dashed border-white/10 px-5 text-center text-sm text-zinc-500">
      {children}
    </div>
  )
}

export function DataPanel({ title, description, children, className = '' }) {
  return (
    <section className={`rounded-2xl border border-white/10 bg-gradient-to-br from-white/[0.035] via-white/[0.02] to-white/[0.01] p-5 shadow-[0_16px_40px_rgba(0,0,0,.12)] sm:p-6 ${className}`}>
      {(title || description) && (
        <div className="mb-5">
          {title && <h2 className="flex items-center gap-2 text-base font-semibold text-white"><span aria-hidden="true" className="h-1.5 w-1.5 rounded-full bg-red-500 shadow-[0_0_12px_rgba(225,6,0,.6)]" />{title}</h2>}
          {description && <p className="mt-1 text-xs leading-5 text-zinc-500">{description}</p>}
        </div>
      )}
      {children}
    </section>
  )
}

export function MetricCard({ label, value, note }) {
  return (
    <article className="relative overflow-hidden rounded-xl border border-white/10 bg-gradient-to-br from-white/[0.045] to-white/[0.015] p-5">
      <span aria-hidden="true" className="absolute inset-y-4 left-0 w-0.5 rounded-r-full bg-red-500/75" />
      <p className="text-xs font-medium uppercase tracking-[0.16em] text-zinc-500">{label}</p>
      <p className="mt-3 break-words text-2xl font-semibold tracking-tight text-white">{value}</p>
      {note && <p className="mt-2 text-xs text-zinc-500">{note}</p>}
    </article>
  )
}
