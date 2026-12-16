import { ArrowRight, BarChart3, Gauge, GitCompareArrows, Thermometer } from 'lucide-react'
import { Link } from 'react-router-dom'
import FeatureCard from '../components/FeatureCard'

function Home() {
  return (
    <>
      <section className="relative overflow-hidden">
        <div className="pointer-events-none absolute inset-0 opacity-30" aria-hidden="true">
          <div className="absolute left-[8%] top-20 h-px w-[84%] -rotate-[18deg] bg-gradient-to-r from-transparent via-red-500/40 to-transparent" />
          <div className="absolute left-[12%] top-44 h-px w-[76%] -rotate-[18deg] bg-gradient-to-r from-transparent via-white/20 to-transparent" />
        </div>

        <div className="relative mx-auto grid max-w-7xl items-center gap-12 px-5 py-20 lg:grid-cols-[1.15fr_.85fr] lg:px-8 lg:py-28">
          <div>
            <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-red-500/20 bg-red-500/8 px-3 py-1.5 text-xs font-semibold uppercase tracking-[0.18em] text-red-400">
              Formula 1 analytics
            </div>
            <h1 className="max-w-3xl text-5xl font-semibold leading-[0.96] tracking-[-0.055em] text-white sm:text-6xl lg:text-7xl">
              Strategy starts with
              <span className="block text-red-500">the data.</span>
            </h1>
            <p className="mt-7 max-w-2xl text-base leading-7 text-zinc-400 sm:text-lg">
              Explore tyre degradation, model-based lap-time changes, and empirical pit-stop strategies through a unified motorsport analytics platform.
            </p>
            <div className="mt-9 flex flex-wrap gap-3">
              <Link to="/dashboard" className="inline-flex items-center gap-2 rounded-lg bg-red-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-red-500">
                Open dashboard <ArrowRight size={17} />
              </Link>
              <Link to="/about" className="inline-flex items-center rounded-lg border border-white/10 px-5 py-3 text-sm font-semibold text-zinc-200 transition hover:border-white/20 hover:bg-white/5">
                Project methodology
              </Link>
            </div>
          </div>

          <div className="relative hidden min-h-[390px] lg:block" aria-hidden="true">
            <div className="absolute right-3 top-8 h-[300px] w-[300px] rotate-45 rounded-[4rem] border border-white/8" />
            <div className="absolute right-12 top-16 h-[300px] w-[300px] rotate-45 rounded-[4rem] border border-red-500/20" />
            <div className="absolute right-24 top-28 grid h-24 w-24 rotate-45 place-items-center rounded-3xl bg-red-600 shadow-[0_30px_80px_rgba(225,6,0,.28)]">
              <Gauge className="-rotate-45 text-white" size={42} strokeWidth={1.4} />
            </div>
          </div>
        </div>
      </section>

      <section className="border-y border-white/8 bg-white/[0.015]">
        <div className="mx-auto max-w-7xl px-5 py-16 lg:px-8 lg:py-20">
          <div className="mb-8 max-w-2xl">
            <p className="text-xs font-bold uppercase tracking-[0.24em] text-red-500">Core capabilities</p>
            <h2 className="mt-3 text-3xl font-semibold tracking-tight text-white">A complete race-analysis workflow</h2>
          </div>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <FeatureCard icon={Gauge} title="Tyre prediction" description="Estimate relative lap-time change from stint and race context using the trained pipeline." accent />
            <FeatureCard icon={Thermometer} title="Compound analysis" description="Explore empirical tyre-age curves across SOFT, MEDIUM, and HARD compounds." />
            <FeatureCard icon={GitCompareArrows} title="Strategy simulator" description="Compare compound and stint plans using the existing empirical optimization algorithm." />
            <FeatureCard icon={BarChart3} title="Model analytics" description="Review model metrics, feature importance, and limitations without overstating performance." />
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-5 py-16 lg:px-8 lg:py-20">
        <div className="grid gap-8 rounded-3xl border border-white/8 bg-gradient-to-br from-white/[0.04] to-transparent p-7 sm:p-10 lg:grid-cols-[1fr_auto] lg:items-center">
          <div>
            <p className="text-xs font-bold uppercase tracking-[0.24em] text-zinc-500">Technology stack</p>
            <h2 className="mt-3 text-2xl font-semibold text-white">Built for interactive ML demonstrations</h2>
            <p className="mt-3 max-w-2xl text-sm leading-7 text-zinc-400">
              React and Vite for the interface, FastAPI for the service layer, and the existing HistGradientBoostingRegressor pipeline for tyre-performance predictions.
            </p>
          </div>
          <Link to="/dashboard" className="inline-flex items-center justify-center gap-2 rounded-lg border border-white/10 px-5 py-3 text-sm font-semibold text-white transition hover:border-red-500/40 hover:bg-red-500/10">
            Enter analysis <ArrowRight size={16} />
          </Link>
        </div>
      </section>
    </>
  )
}

export default Home
