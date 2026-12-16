import { useMemo, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { DataPanel, EmptyState, ErrorState, LoadingState } from '../components/AsyncState'
import PageHeader from '../components/PageHeader'
import { useApiResource } from '../hooks/useApiResource'
import { getFeatureImportance, getTyreCurves } from '../services/f1Api'

const compoundColors = { SOFT: '#ef4444', MEDIUM: '#facc15', HARD: '#e4e4e7' }
const EMPTY_CURVES = []
const fuelLines = [
  { key: 'no_correction', label: '0.00 · no correction', color: '#e4e4e7' },
  { key: 'corrected_003', label: '0.03 s/kg', color: '#f87171' },
  { key: 'corrected_005', label: '0.05 s/kg', color: '#fb923c' },
  { key: 'corrected_007', label: '0.07 s/kg', color: '#c084fc' },
]

function CurveTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null
  return (
    <div className="rounded-xl border border-zinc-700 bg-zinc-900/95 px-3 py-2.5 text-xs shadow-xl">
      <p className="mb-2 font-semibold text-white">Tyre age {label} laps</p>
      {payload.map((point) => {
        const observationCount = point.payload[`${point.dataKey}_observations`] ?? point.payload.observations
        return (
          <p key={point.dataKey} className="flex items-center justify-between gap-5 py-0.5 text-zinc-300">
            <span style={{ color: point.color }}>{point.name}</span>
            <span className="font-mono">{Number(point.value).toFixed(3)}{observationCount == null ? '' : ` · n=${observationCount}`}</span>
          </p>
        )
      })}
    </div>
  )
}

function Analytics() {
  const featureResource = useApiResource(getFeatureImportance)
  const curveResource = useApiResource(getTyreCurves)
  const [selectedCompound, setSelectedCompound] = useState('SOFT')

  const curvePoints = curveResource.data?.curves ?? EMPTY_CURVES
  const compounds = useMemo(
    () => [...new Set(curvePoints.map((point) => point.compound).filter((name) => ['SOFT', 'MEDIUM', 'HARD'].includes(name)))],
    [curvePoints],
  )
  const baselineData = useMemo(() => {
    const ages = new Map()
    for (const point of curvePoints) {
      if (!compounds.includes(point.compound)) continue
      const current = ages.get(point.tyre_age) ?? { tyre_age: point.tyre_age }
      current[point.compound] = point.no_correction
      current[`${point.compound}_observations`] = point.observations
      ages.set(point.tyre_age, current)
    }
    return [...ages.values()].sort((first, second) => first.tyre_age - second.tyre_age)
  }, [compounds, curvePoints])
  const selectedCurve = useMemo(
    () => curvePoints
      .filter((point) => point.compound === selectedCompound)
      .map((point) => ({
        tyre_age: point.tyre_age,
        observations: point.observations,
        no_correction: point.no_correction,
        corrected_003: point.fuel_corrected_curves['0.03'],
        corrected_005: point.fuel_corrected_curves['0.05'],
        corrected_007: point.fuel_corrected_curves['0.07'],
      }))
      .sort((first, second) => first.tyre_age - second.tyre_age),
    [curvePoints, selectedCompound],
  )
  const allObservationCounts = curvePoints.map((point) => point.observations)
  const minimumObservations = allObservationCounts.length ? Math.min(...allObservationCounts) : null
  const maximumObservations = allObservationCounts.length ? Math.max(...allObservationCounts) : null

  async function retry() {
    await Promise.all([featureResource.reload(), curveResource.reload()])
  }

  const error = featureResource.error || curveResource.error
  const loading = featureResource.loading || curveResource.loading

  return (
    <section className="mx-auto max-w-7xl px-5 py-10 lg:px-8 lg:py-14">
      <PageHeader
        eyebrow="Data explorer / model and tyres"
        title="Analytics"
        description="Permutation importance and empirical tyre-age curves loaded from the project’s exported data."
      />

      {loading && <LoadingState label="Loading feature importance and tyre curves…" />}
      {!loading && error && <ErrorState message={error} onRetry={retry} />}
      {!loading && !error && (!featureResource.data || !curveResource.data) && (
        <EmptyState>Analytics artifacts are not available.</EmptyState>
      )}
      {!loading && !error && featureResource.data && curveResource.data && (
        <div className="space-y-6">
          <DataPanel title="Permutation feature importance" description="Values are read from feature_importance.csv. Negative importance values are retained as exported.">
            {featureResource.data.features.length ? (
              <div className="h-[340px] w-full sm:h-[390px]" role="img" aria-label="Horizontal bar chart of permutation feature importance">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={featureResource.data.features} layout="vertical" margin={{ top: 8, right: 24, left: 4, bottom: 8 }}>
                    <CartesianGrid stroke="#27272a" strokeDasharray="3 3" horizontal={false} />
                    <XAxis type="number" tick={{ fill: '#a1a1aa', fontSize: 11 }} tickLine={false} axisLine={{ stroke: '#3f3f46' }} />
                    <YAxis type="category" dataKey="feature_name" width={112} tick={{ fill: '#d4d4d8', fontSize: 12 }} tickLine={false} axisLine={false} />
                    <ReferenceLine x={0} stroke="#71717a" />
                    <Tooltip
                      cursor={{ fill: 'rgba(255,255,255,.035)' }}
                      contentStyle={{ background: '#18181b', border: '1px solid #3f3f46', borderRadius: 12, color: '#f4f4f5' }}
                      formatter={(value) => [Number(value).toFixed(5), 'Permutation importance']}
                    />
                    <Bar dataKey="importance" name="Importance" fill="#e10600" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : <EmptyState>No feature importance values were returned.</EmptyState>}
          </DataPanel>

          <DataPanel title="Empirical tyre-age curves" description="No-correction mean lap-time change by tyre age and compound. Tooltips include each exported observation count.">
            {baselineData.length ? (
              <div className="h-[350px] w-full sm:h-[390px]" role="img" aria-label="Line chart of empirical tyre degradation curves for SOFT, MEDIUM, and HARD">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={baselineData} margin={{ top: 12, right: 20, left: 4, bottom: 8 }}>
                    <CartesianGrid stroke="#27272a" strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="tyre_age" type="number" domain={['dataMin', 'dataMax']} tick={{ fill: '#a1a1aa', fontSize: 11 }} tickLine={false} axisLine={{ stroke: '#3f3f46' }} />
                    <YAxis tick={{ fill: '#a1a1aa', fontSize: 11 }} tickLine={false} axisLine={false} width={48} />
                    <Tooltip content={<CurveTooltip />} />
                    <Legend />
                    {compounds.map((compound) => (
                      <Line key={compound} type="monotone" dataKey={compound} name={compound} stroke={compoundColors[compound]} strokeWidth={2} dot={false} connectNulls={false} activeDot={{ r: 4 }} />
                    ))}
                  </LineChart>
                </ResponsiveContainer>
              </div>
            ) : <EmptyState>No dry-compound curve rows were returned.</EmptyState>}
          </DataPanel>

          <div className="grid gap-4 lg:grid-cols-[1fr_auto]">
            <DataPanel title="Fuel sensitivity comparison" description="Compare corrected and uncorrected empirical curves for one compound. Fuel correction values are assumptions, not measured telemetry.">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                <label htmlFor="curve-compound" className="text-xs font-medium text-zinc-400">Compound to compare</label>
                <select
                  id="curve-compound"
                  value={selectedCompound}
                  onChange={(event) => setSelectedCompound(event.target.value)}
                  className="rounded-lg border border-white/10 bg-zinc-950 px-3 py-2 text-sm text-white outline-none focus:border-red-500/60"
                >
                  {compounds.map((compound) => <option key={compound}>{compound}</option>)}
                </select>
              </div>
              {selectedCurve.length ? (
                <div className="h-[330px] w-full" role="img" aria-label={`Fuel sensitivity curves for ${selectedCompound}`}>
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={selectedCurve} margin={{ top: 12, right: 16, left: 4, bottom: 8 }}>
                      <CartesianGrid stroke="#27272a" strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="tyre_age" type="number" domain={['dataMin', 'dataMax']} tick={{ fill: '#a1a1aa', fontSize: 11 }} tickLine={false} axisLine={{ stroke: '#3f3f46' }} />
                      <YAxis tick={{ fill: '#a1a1aa', fontSize: 11 }} tickLine={false} axisLine={false} width={48} />
                      <Tooltip content={<CurveTooltip />} />
                      <Legend />
                      {fuelLines.map((line) => (
                        <Line key={line.key} type="monotone" dataKey={line.key} name={line.label} stroke={line.color} strokeWidth={2} dot={false} activeDot={{ r: 4 }} />
                      ))}
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              ) : <EmptyState>No curve data exists for {selectedCompound}.</EmptyState>}
            </DataPanel>

            <DataPanel title="Observation coverage" description="Simulator curve observation threshold: 30.">
              <p className="text-3xl font-semibold text-white">{curvePoints.length.toLocaleString()}</p>
              <p className="mt-1 text-xs text-zinc-500">Exported tyre-age data points</p>
              <div className="mt-5 space-y-3 border-t border-white/8 pt-4 text-sm">
                <p className="flex justify-between gap-5 text-zinc-400"><span>Minimum observations</span><strong className="font-mono text-zinc-200">{minimumObservations?.toLocaleString() ?? '—'}</strong></p>
                <p className="flex justify-between gap-5 text-zinc-400"><span>Maximum observations</span><strong className="font-mono text-zinc-200">{maximumObservations?.toLocaleString() ?? '—'}</strong></p>
              </div>
              <p className="mt-4 text-xs leading-5 text-zinc-500">Observation counts come from tyre_age_curves.csv. Values below the documented threshold are not silently filled in.</p>
            </DataPanel>
          </div>
        </div>
      )}
    </section>
  )
}

export default Analytics
