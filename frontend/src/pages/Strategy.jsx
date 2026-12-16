import { useState } from 'react'
import { ArrowRight, Flag, Gauge, Route } from 'lucide-react'
import { DataPanel, EmptyState } from '../components/AsyncState'
import CompoundStintBar from '../components/CompoundStintBar'
import PageHeader from '../components/PageHeader'
import { getErrorMessage } from '../hooks/useApiResource'
import { optimizeStrategy } from '../services/f1Api'

const sensitivities = ['0.00', '0.03', '0.05', '0.07']
const formatCost = (value) => Number(value).toFixed(3)

function Strategy() {
  const [fuelSensitivity, setFuelSensitivity] = useState('0.00')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleOptimize(event) {
    event.preventDefault()
    if (loading) return

    setLoading(true)
    setError('')
    setResult(null)
    try {
      const data = await optimizeStrategy({ fuel_sensitivity: Number(fuelSensitivity), race_laps: 57 })
      setResult(data)
    } catch (requestError) {
      setError(getErrorMessage(requestError))
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="mx-auto max-w-7xl px-5 py-10 lg:px-8 lg:py-14">
      <PageHeader
        eyebrow="Strategy lab / empirical optimizer"
        title="Pit-stop strategy simulator"
        description="Explore the existing tyre-age curve optimizer. This module is independent of the ML lap-time prediction model."
      />

      <div className="grid min-w-0 grid-cols-[minmax(0,1fr)] items-start gap-6 lg:grid-cols-[320px_minmax(0,1fr)]">
        <aside className="min-w-0 space-y-4">
          <form onSubmit={handleOptimize} className="rounded-2xl border border-white/8 bg-white/[0.025] p-5">
            <label htmlFor="fuel-sensitivity" className="text-sm font-semibold text-white">Fuel sensitivity</label>
            <p className="mt-1 text-xs leading-5 text-zinc-500">Assumed correction value (seconds/kg), not measured telemetry.</p>
            <select
              id="fuel-sensitivity"
              value={fuelSensitivity}
              onChange={(event) => {
                setFuelSensitivity(event.target.value)
                setResult(null)
                setError('')
              }}
              disabled={loading}
              className="mt-4 w-full rounded-lg border border-white/10 bg-zinc-950 px-3 py-3 text-sm text-white outline-none focus:border-red-500/60 disabled:opacity-60"
            >
              {sensitivities.map((value) => <option key={value} value={value}>{value} s/kg</option>)}
            </select>
            <button type="submit" disabled={loading} className="mt-4 flex min-h-11 w-full items-center justify-center gap-2 rounded-lg bg-red-600 px-4 py-3 text-sm font-semibold text-white transition hover:bg-red-500 disabled:cursor-not-allowed disabled:opacity-60">
              {loading ? (
                <>
                  <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/35 border-t-white" />
                  Optimizing…
                </>
              ) : <>Optimize 57-lap race <ArrowRight size={16} /></>}
            </button>
            {error && <p className="mt-4 rounded-lg border border-red-500/20 bg-red-500/[0.06] px-3 py-2.5 text-xs leading-5 text-red-200" role="alert">{error}</p>}
          </form>

          <div className="rounded-2xl border border-white/8 bg-white/[0.025] p-5">
            <h2 className="text-sm font-semibold text-white">Optimizer assumptions</h2>
            <ul className="mt-4 space-y-3 text-xs leading-5 text-zinc-400">
              <li className="flex gap-2"><Flag size={15} className="mt-0.5 shrink-0 text-red-400" /> Bahrain International Circuit · 57 laps</li>
              <li className="flex gap-2"><Route size={15} className="mt-0.5 shrink-0 text-red-400" /> SOFT, MEDIUM, and HARD compounds</li>
              <li className="flex gap-2"><Gauge size={15} className="mt-0.5 shrink-0 text-red-400" /> Minimum stint: 5 laps · pit loss: 23.115 seconds</li>
            </ul>
          </div>
          <p className="px-1 text-xs leading-5 text-zinc-500">
            Estimated cost is a relative score from empirical tyre curves and assumed pit loss. It is not total race time.
          </p>
        </aside>

        <div className="min-w-0 space-y-5">
          {!result && !loading && !error && (
            <EmptyState>Choose a fuel sensitivity and run the optimizer to see the real strategy results.</EmptyState>
          )}
          {loading && (
            <div className="flex min-h-56 flex-col items-center justify-center gap-3 rounded-2xl border border-white/8 bg-white/[0.02] text-sm text-zinc-400" role="status">
              <span className="h-6 w-6 animate-spin rounded-full border-2 border-white/15 border-t-red-500" />
              Searching tyre-age curve coverage and valid stint allocations…
            </div>
          )}
          {result && (
            <>
              <DataPanel
                title="Recommended strategy"
                description={`${result.circuit} · ${result.race_laps} laps · fuel sensitivity ${result.fuel_sensitivity.toFixed(2)} s/kg`}
              >
                <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
                  <div className="rounded-xl border border-red-500/15 bg-red-500/[0.05] p-4 sm:col-span-2">
                    <p className="mb-3 text-xs uppercase tracking-[0.16em] text-zinc-400">Compound sequence · {result.best_strategy.stint_lengths.length} stints</p>
                    <CompoundStintBar
                      compounds={result.best_strategy.compound_plan}
                      stintLengths={result.best_strategy.stint_lengths}
                      label="Recommended compound and stint sequence"
                    />
                  </div>
                  <div className="rounded-xl border border-white/8 bg-zinc-950/60 p-4">
                    <p className="text-xs uppercase tracking-[0.16em] text-zinc-500">Pit stops</p>
                    <p className="mt-2 text-2xl font-semibold text-white">{result.best_strategy.stops}</p>
                  </div>
                  <div className="rounded-xl border border-white/8 bg-zinc-950/60 p-4">
                    <p className="text-xs uppercase tracking-[0.16em] text-zinc-500">Estimated cost score</p>
                    <p className="mt-2 text-2xl font-semibold text-white">{formatCost(result.best_strategy.estimated_cost)}</p>
                  </div>
                  <div className="rounded-xl border border-white/8 bg-zinc-950/60 p-4">
                    <p className="text-xs uppercase tracking-[0.16em] text-zinc-500">Tyre cost score</p>
                    <p className="mt-2 text-xl font-semibold text-white">{formatCost(result.best_strategy.tyre_cost)}</p>
                  </div>
                  <div className="rounded-xl border border-white/8 bg-zinc-950/60 p-4">
                    <p className="text-xs uppercase tracking-[0.16em] text-zinc-500">Pit-loss contribution</p>
                    <p className="mt-2 text-xl font-semibold text-white">{formatCost(result.best_strategy.pit_loss)}</p>
                  </div>
                </div>
                <p className="mt-4 text-xs leading-5 text-zinc-500">{result.estimated_cost_explanation}</p>
              </DataPanel>

              <DataPanel title="Top candidate strategies" description="Ordered by estimated cost by the backend optimizer.">
                {result.top_candidates.length ? (
                  <div className="overflow-x-auto rounded-lg focus-visible:outline-offset-2" role="region" aria-label="Top candidate strategies; scroll horizontally to view all columns" tabIndex={0}>
                    <table className="w-full min-w-[700px] text-left text-sm">
                      <thead>
                        <tr className="border-b border-white/8 text-xs uppercase tracking-[0.12em] text-zinc-500">
                          <th className="px-3 py-3 font-medium">Rank</th>
                          <th className="px-3 py-3 font-medium">Compound plan</th>
                          <th className="px-3 py-3 font-medium">Stint lengths</th>
                          <th className="px-3 py-3 font-medium">Stops</th>
                          <th className="px-3 py-3 text-right font-medium">Tyre score</th>
                          <th className="px-3 py-3 text-right font-medium">Pit loss</th>
                          <th className="px-3 py-3 text-right font-medium">Estimated score</th>
                        </tr>
                      </thead>
                      <tbody>
                        {result.top_candidates.map((candidate, index) => (
                          <tr key={`${candidate.compound_plan}-${candidate.stint_plan}`} className="border-b border-white/5 text-zinc-300 last:border-0">
                            <td className="px-3 py-3 font-mono text-zinc-500">{String(index + 1).padStart(2, '0')}</td>
                            <td className="px-3 py-3 font-medium text-white">{candidate.compound_plan}</td>
                            <td className="px-3 py-3">{candidate.stint_lengths.join(' → ')}</td>
                            <td className="px-3 py-3">{candidate.stops}</td>
                            <td className="px-3 py-3 text-right font-mono">{formatCost(candidate.tyre_cost)}</td>
                            <td className="px-3 py-3 text-right font-mono">{formatCost(candidate.pit_loss)}</td>
                            <td className="px-3 py-3 text-right font-mono text-white">{formatCost(candidate.estimated_cost)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : <EmptyState>The optimizer returned no candidate strategies.</EmptyState>}
                <div className="mt-5 grid gap-2 border-t border-white/8 pt-4 text-xs text-zinc-500 sm:grid-cols-2">
                  <p>Coverage-valid strategies: {result.audit.coverage_valid_strategies.toLocaleString()}</p>
                  <p>Excluded by curve coverage: {result.audit.excluded_by_coverage.toLocaleString()}</p>
                </div>
              </DataPanel>
            </>
          )}
        </div>
      </div>
    </section>
  )
}

export default Strategy
