import { Activity, CircleGauge, Database, Flag, Layers3 } from 'lucide-react'
import { useApiResource } from '../hooks/useApiResource'
import { getDashboardSummary } from '../services/f1Api'
import PageHeader from '../components/PageHeader'
import { DataPanel, EmptyState, ErrorState, LoadingState, MetricCard } from '../components/AsyncState'

const formatMetric = (value) => Number(value).toFixed(4)

function Dashboard() {
  const { data, loading, error, reload } = useApiResource(getDashboardSummary)

  return (
    <section className="mx-auto max-w-7xl px-5 py-10 lg:px-8 lg:py-14">
      <PageHeader
        eyebrow="Race intelligence / overview"
        title="Model and race overview"
        description="Evaluation metrics and supported scenarios loaded from the project’s exported artifacts."
      />

      {loading && <LoadingState label="Loading verified dashboard metrics…" />}
      {!loading && error && <ErrorState message={error} onRetry={reload} />}
      {!loading && !error && !data && <EmptyState>Dashboard summary is not available.</EmptyState>}
      {!loading && !error && data && (
        <div className="space-y-6">
          <DataPanel title="Prediction model" description={`${data.model_name} · target: ${data.target_variable}`}>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              <MetricCard label="Test MAE" value={formatMetric(data.test_metrics.mae)} note="Lower is better" />
              <MetricCard label="Test RMSE" value={formatMetric(data.test_metrics.rmse)} note="Lower is better" />
              <MetricCard label="Test R²" value={formatMetric(data.test_metrics.r2)} note="Held-out race evaluation" />
              <MetricCard label="Test samples" value={data.test_samples.toLocaleString()} note="Held-out examples" />
            </div>
          </DataPanel>

          <div className="grid gap-4 lg:grid-cols-2">
            <DataPanel title="Dummy baseline" description="Reference scores from the same exported evaluation report.">
              <div className="grid gap-3 sm:grid-cols-3">
                <MetricCard label="Baseline MAE" value={formatMetric(data.dummy_baseline.mae)} />
                <MetricCard label="Baseline RMSE" value={formatMetric(data.dummy_baseline.rmse)} />
                <MetricCard label="Baseline R²" value={formatMetric(data.dummy_baseline.r2)} />
              </div>
            </DataPanel>
            <DataPanel title="Improvement over baseline" description="Measured reductions reported in model_metrics.json.">
              <div className="grid gap-3 sm:grid-cols-2">
                <MetricCard label="MAE reduction" value={`${data.mae_improvement_percent.toFixed(2)}%`} />
                <MetricCard label="RMSE reduction" value={`${data.rmse_improvement_percent.toFixed(2)}%`} />
              </div>
            </DataPanel>
          </div>

          <div className="grid gap-4 md:grid-cols-3">
            <DataPanel title="Supported compounds">
              {data.available_compounds.length ? (
                <div className="flex flex-wrap gap-2">
                  {data.available_compounds.map((compound) => (
                    <span key={compound} className="rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-xs font-semibold tracking-wide text-zinc-200">
                      {compound}
                    </span>
                  ))}
                </div>
              ) : <EmptyState>No compounds were reported.</EmptyState>}
            </DataPanel>
            <DataPanel title="Fuel sensitivity scenarios" description="Assumptions in seconds per kilogram.">
              {data.fuel_sensitivity_scenarios.length ? (
                <div className="flex flex-wrap gap-2">
                  {data.fuel_sensitivity_scenarios.map((scenario) => (
                    <span key={scenario} className="rounded-lg border border-red-500/15 bg-red-500/[0.06] px-3 py-2 font-mono text-sm text-red-200">
                      {scenario.toFixed(2)}
                    </span>
                  ))}
                </div>
              ) : <EmptyState>No sensitivity scenarios were reported.</EmptyState>}
            </DataPanel>
            <DataPanel title="Analysis scope">
              <ul className="space-y-3 text-sm text-zinc-400">
                <li className="flex items-center gap-2"><CircleGauge size={16} className="text-red-400" /> Relative lap-time change</li>
                <li className="flex items-center gap-2"><Layers3 size={16} className="text-red-400" /> Empirical tyre-age curves</li>
                <li className="flex items-center gap-2"><Flag size={16} className="text-red-400" /> Strategy optimizer is a separate module</li>
                <li className="flex items-center gap-2"><Database size={16} className="text-red-400" /> {data.test_samples.toLocaleString()} evaluation samples</li>
                <li className="flex items-center gap-2"><Activity size={16} className="text-red-400" /> Fuel correction is an assumption</li>
              </ul>
            </DataPanel>
          </div>
          <p className="text-xs leading-5 text-zinc-500">
            The model predicts relative lap-time change; it does not predict absolute lap time or directly generate pit-stop strategies.
          </p>
        </div>
      )}
    </section>
  )
}

export default Dashboard
