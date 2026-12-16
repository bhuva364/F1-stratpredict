import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { GitCompareArrows } from 'lucide-react'
import { DataPanel, EmptyState, ErrorState, LoadingState } from '../components/AsyncState'
import PageHeader from '../components/PageHeader'
import { useApiResource } from '../hooks/useApiResource'
import { getActualComparison } from '../services/f1Api'

const formatScore = (value) => Number(value).toFixed(3)

function Comparison() {
  const { data, loading, error, reload } = useApiResource(getActualComparison)

  const chartData = data?.comparisons.map((item) => ({
    sensitivity: item.fuel_sensitivity.toFixed(2),
    actual: item.actual_estimated_cost,
    simulator: item.simulator_estimated_cost,
  })) ?? []

  return (
    <section className="mx-auto max-w-7xl px-5 py-10 lg:px-8 lg:py-14">
      <PageHeader
        eyebrow="Strategy comparison / Bahrain 2024"
        title="Actual vs simulator"
        description="Exported estimated costs compared with strategies computed by the empirical optimizer."
      />

      {loading && <LoadingState label="Loading comparison and optimizer strategies…" />}
      {!loading && error && <ErrorState message={error} onRetry={reload} />}
      {!loading && !error && !data && <EmptyState>Strategy comparison data is not available.</EmptyState>}
      {!loading && !error && data && (
        <div className="space-y-6">
          <div className="grid gap-4 lg:grid-cols-[.8fr_1.2fr]">
            <DataPanel title="Actual Verstappen strategy" description={`${data.actual_strategy.circuit} · ${data.actual_strategy.season}`}>
              <div className="flex items-center gap-2 text-red-300"><GitCompareArrows size={17} /><span className="text-lg font-semibold text-white">{data.actual_strategy.compound_plan.join(' → ')}</span></div>
              <p className="mt-3 text-sm text-zinc-400">Stints: {data.actual_strategy.stint_lengths.join(' → ')} laps</p>
              <p className="mt-1 text-sm text-zinc-400">Pit stops: {data.actual_strategy.stops}</p>
            </DataPanel>
            <DataPanel title="Comparison methodology">
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="rounded-xl border border-white/8 bg-zinc-950/60 p-4">
                  <p className="text-xs uppercase tracking-[0.14em] text-zinc-500">Simulator curve threshold</p>
                  <p className="mt-2 text-xl font-semibold text-white">{data.simulator_curve_observation_threshold} observations</p>
                </div>
                <div className="rounded-xl border border-white/8 bg-zinc-950/60 p-4">
                  <p className="text-xs uppercase tracking-[0.14em] text-zinc-500">Actual evaluation threshold</p>
                  <p className="mt-2 text-xl font-semibold text-white">{data.actual_curve_observation_threshold} observations</p>
                </div>
              </div>
              <p className="mt-4 text-xs leading-5 text-zinc-500">{data.estimated_cost_explanation}</p>
            </DataPanel>
          </div>

          <DataPanel title="Estimated cost by fuel sensitivity" description="Relative score from the exported strategy comparison; not total race time.">
            {chartData.length ? (
              <div className="h-[320px] w-full sm:h-[360px]" role="img" aria-label="Grouped bar chart comparing actual and simulator estimated costs">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData} margin={{ top: 12, right: 12, left: 0, bottom: 8 }} barGap={5}>
                    <CartesianGrid stroke="#27272a" strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="sensitivity" tick={{ fill: '#a1a1aa', fontSize: 12 }} tickLine={false} axisLine={{ stroke: '#3f3f46' }} />
                    <YAxis tick={{ fill: '#a1a1aa', fontSize: 11 }} tickLine={false} axisLine={false} width={48} />
                    <Tooltip
                      cursor={{ fill: 'rgba(255,255,255,.04)' }}
                      contentStyle={{ background: '#18181b', border: '1px solid #3f3f46', borderRadius: 12, color: '#f4f4f5' }}
                      formatter={(value, name) => [formatScore(value), name === 'actual' ? 'Actual estimated cost' : 'Simulator estimated cost']}
                      labelFormatter={(value) => `Fuel sensitivity: ${value} s/kg`}
                    />
                    <Legend formatter={(value) => value === 'actual' ? 'Actual estimated cost' : 'Simulator estimated cost'} />
                    <Bar dataKey="actual" name="actual" fill="#71717a" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="simulator" name="simulator" fill="#e10600" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : <EmptyState>No comparison rows were returned.</EmptyState>}
          </DataPanel>

          {data.comparisons.length > 0 && (
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              {data.comparisons.map((item) => (
                <DataPanel key={item.fuel_sensitivity} title={`${item.fuel_sensitivity.toFixed(2)} s/kg`} description={`Fuel sensitivity assumption · ${item.actual_stops} actual stops`}>
                  <p className="text-xs uppercase tracking-[0.14em] text-zinc-500">Simulator plan</p>
                  <p className="mt-2 font-semibold text-white">{item.simulator_strategy.compound_plan.join(' → ')}</p>
                  <p className="mt-1 text-xs text-zinc-400">
                    Stints {item.simulator_strategy.stint_lengths.join(' → ')} · {item.simulator_strategy.stops} {item.simulator_strategy.stops === 1 ? 'stop' : 'stops'}
                  </p>
                  <div className="mt-4 space-y-2 border-t border-white/8 pt-4 text-xs">
                    <p className="flex justify-between gap-2 text-zinc-400"><span>Simulator score</span><strong className="font-mono text-zinc-200">{formatScore(item.simulator_estimated_cost)}</strong></p>
                    <p className="flex justify-between gap-2 text-zinc-400"><span>Actual score</span><strong className="font-mono text-zinc-200">{formatScore(item.actual_estimated_cost)}</strong></p>
                    <p className="flex justify-between gap-2 text-zinc-300"><span>Difference</span><strong className="font-mono text-white">{formatScore(item.cost_difference)}</strong></p>
                  </div>
                </DataPanel>
              ))}
            </div>
          )}
        </div>
      )}
    </section>
  )
}

export default Comparison
