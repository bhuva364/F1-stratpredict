function FeatureCard({ icon: Icon, title, description, accent = false }) {
  return (
    <article className="group rounded-2xl border border-white/8 bg-white/[0.025] p-6 transition hover:border-red-500/30 hover:bg-white/[0.04]">
      <div className={`mb-5 grid h-11 w-11 place-items-center rounded-xl ${accent ? 'bg-red-600 text-white' : 'border border-white/10 bg-white/5 text-zinc-300'}`}>
        <Icon size={20} strokeWidth={1.8} />
      </div>
      <h3 className="text-base font-semibold text-white">{title}</h3>
      <p className="mt-2 text-sm leading-6 text-zinc-400">{description}</p>
    </article>
  )
}

export default FeatureCard
