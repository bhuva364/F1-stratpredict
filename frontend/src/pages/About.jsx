function About() {
  return (
    <section className="mx-auto max-w-5xl px-5 py-16 lg:px-8 lg:py-24">
      <p className="text-xs font-bold uppercase tracking-[0.24em] text-red-500">Project overview</p>
      <h1 className="mt-3 max-w-3xl text-4xl font-semibold tracking-tight text-white sm:text-5xl">
        Formula 1 strategy through transparent modelling
      </h1>
      <p className="mt-6 max-w-3xl text-base leading-8 text-zinc-400">
        F1 StratPredict is an academic AIML project for exploring tyre degradation and pit-stop strategy. It combines a trained regression pipeline with a separate empirical strategy optimizer.
      </p>

      <div className="mt-12 grid gap-4 md:grid-cols-2">
        {[
          ['Problem', 'Formula 1 teams must evaluate compound performance and stint length under uncertainty.'],
          ['Model', 'The existing HistGradientBoostingRegressor predicts relative lap-time change named lap_time_change_3.'],
          ['Optimizer', 'The separate empirical model uses tyre-age curves, pit-loss assumptions, and minimum stint constraints.'],
          ['Limitations', 'Fuel sensitivity values are assumptions, and estimated costs are not guaranteed race outcomes.'],
        ].map(([title, text]) => (
          <article key={title} className="rounded-2xl border border-white/8 bg-white/[0.025] p-6">
            <h2 className="text-lg font-semibold text-white">{title}</h2>
            <p className="mt-3 text-sm leading-7 text-zinc-400">{text}</p>
          </article>
        ))}
      </div>

      <div className="mt-12 rounded-2xl border border-red-500/15 bg-red-500/[0.04] p-6 text-sm leading-7 text-zinc-300">
        <strong className="text-white">Important:</strong> Tyre-performance predictions do not generate pit-stop strategies. The machine-learning model and empirical optimizer are independent modules.
      </div>
    </section>
  )
}

export default About
