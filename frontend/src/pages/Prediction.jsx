import { useState } from 'react'
import { ArrowRight, CheckCircle2 } from 'lucide-react'
import PageHeader from '../components/PageHeader'
import { getErrorMessage } from '../hooks/useApiResource'
import { predictTyrePerformance } from '../services/f1Api'

const initialForm = {
  tyre_age: '10',
  compound: 'MEDIUM',
  lap_number: '15',
  total_laps: '57',
  race_progress: '0.26',
  driver: 'VER',
  team: 'Red Bull',
  circuit: 'Bahrain',
}

const inputClass = 'mt-2 w-full rounded-lg border border-white/10 bg-zinc-950 px-3 py-2.5 text-sm text-white outline-none transition placeholder:text-zinc-600 focus:border-red-500/60 focus:ring-2 focus:ring-red-500/10'
const labelClass = 'text-xs font-medium text-zinc-300'

function Prediction() {
  const [form, setForm] = useState(initialForm)
  const [result, setResult] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  function updateField(event) {
    const { name, value } = event.target
    setForm((current) => ({ ...current, [name]: value }))
    setResult(null)
    setError('')
  }

  async function handleSubmit(event) {
    event.preventDefault()
    if (submitting) return

    const lapNumber = Number(form.lap_number)
    const totalLaps = Number(form.total_laps)
    if (lapNumber > totalLaps) {
      setError('Lap number cannot exceed total laps.')
      setResult(null)
      return
    }

    setSubmitting(true)
    setError('')
    setResult(null)
    try {
      const prediction = await predictTyrePerformance({
        tyre_age: Number(form.tyre_age),
        compound: form.compound,
        lap_number: lapNumber,
        total_laps: totalLaps,
        race_progress: Number(form.race_progress),
        driver: form.driver.trim(),
        team: form.team.trim(),
        circuit: form.circuit.trim(),
      })
      setResult(prediction)
    } catch (requestError) {
      setError(getErrorMessage(requestError))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <section className="mx-auto max-w-7xl px-5 py-10 lg:px-8 lg:py-14">
      <PageHeader
        eyebrow="Model inference / tyre performance"
        title="Lap-time change prediction"
        description="Submit stint and race context to the saved HistGradientBoostingRegressor pipeline."
      />

      <div className="grid items-start gap-6 lg:grid-cols-[1.15fr_.85fr]">
        <form onSubmit={handleSubmit} className="rounded-2xl border border-white/8 bg-white/[0.025] p-5 sm:p-7">
          <div className="mb-6">
            <h2 className="text-base font-semibold text-white">Prediction inputs</h2>
            <p className="mt-1 text-xs leading-5 text-zinc-500">All eight model features are sent as entered. Categorical preprocessing is handled by the saved pipeline.</p>
          </div>
          <div className="grid gap-5 sm:grid-cols-2">
            <label className={labelClass}>
              Tyre age (laps)
              <input className={inputClass} name="tyre_age" type="number" min="4" max="50" step="1" value={form.tyre_age} onChange={updateField} required />
            </label>
            <label className={labelClass}>
              Compound
              <select className={inputClass} name="compound" value={form.compound} onChange={updateField}>
                <option value="SOFT">SOFT</option>
                <option value="MEDIUM">MEDIUM</option>
                <option value="HARD">HARD</option>
              </select>
            </label>
            <label className={labelClass}>
              Lap number
              <input className={inputClass} name="lap_number" type="number" min="1" value={form.lap_number} onChange={updateField} required />
            </label>
            <label className={labelClass}>
              Total race laps
              <input className={inputClass} name="total_laps" type="number" min="1" value={form.total_laps} onChange={updateField} required />
            </label>
            <label className={labelClass}>
              Race progress (0–1)
              <input className={inputClass} name="race_progress" type="number" min="0" max="1" step="0.01" value={form.race_progress} onChange={updateField} required />
            </label>
            <label className={labelClass}>
              Driver
              <input className={inputClass} name="driver" type="text" maxLength="40" value={form.driver} onChange={updateField} required />
            </label>
            <label className={labelClass}>
              Team
              <input className={inputClass} name="team" type="text" maxLength="60" value={form.team} onChange={updateField} required />
            </label>
            <label className={labelClass}>
              Circuit
              <input className={inputClass} name="circuit" type="text" maxLength="80" value={form.circuit} onChange={updateField} required />
            </label>
          </div>
          {error && <p className="mt-5 rounded-lg border border-red-500/20 bg-red-500/[0.06] px-4 py-3 text-sm text-red-200" role="alert">{error}</p>}
          <button
            type="submit"
            disabled={submitting}
            className="mt-6 inline-flex min-h-11 items-center gap-2 rounded-lg bg-red-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-red-500 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {submitting ? (
              <>
                <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/35 border-t-white" />
                Running model…
              </>
            ) : <>Predict lap-time change <ArrowRight size={16} /></>}
          </button>
        </form>

        <aside className="space-y-4">
          {result ? (
            <section className="rounded-2xl border border-emerald-500/20 bg-emerald-500/[0.04] p-6" aria-live="polite">
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.18em] text-emerald-300">
                <CheckCircle2 size={16} /> Model prediction
              </div>
              <p className="mt-5 font-mono text-4xl font-semibold tracking-tight text-white">
                {Number(result.prediction).toFixed(4)}
              </p>
              <p className="mt-2 text-sm text-zinc-400">{result.target_variable}</p>
              <div className="mt-6 border-t border-white/8 pt-5">
                <p className="text-xs font-semibold uppercase tracking-[0.16em] text-zinc-400">{result.model_name}</p>
                <p className="mt-3 text-sm leading-6 text-zinc-300">{result.target_description}</p>
              </div>
            </section>
          ) : (
            <section className="rounded-2xl border border-white/8 bg-white/[0.025] p-6">
              <p className="text-xs font-bold uppercase tracking-[0.2em] text-zinc-500">Output preview</p>
              <h2 className="mt-3 text-xl font-semibold text-white">Your result will appear here</h2>
              <p className="mt-3 text-sm leading-6 text-zinc-400">Submit the form to request a prediction from the actual saved model.</p>
            </section>
          )}
          <div className="rounded-2xl border border-amber-500/15 bg-amber-500/[0.035] p-5 text-sm leading-6 text-amber-100/80">
            <p className="font-semibold text-amber-100">How to read this value</p>
            <p className="mt-2">It is predicted relative lap-time change against the median of the first three laps of the tyre stint—not absolute lap time or a direct tyre-degradation measurement.</p>
          </div>
        </aside>
      </div>
    </section>
  )
}

export default Prediction
