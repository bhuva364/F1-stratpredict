import { Construction } from 'lucide-react'

function ComingSoonPage({ eyebrow, title, description }) {
  return (
    <section className="mx-auto max-w-7xl px-5 py-16 lg:px-8 lg:py-24">
      <div className="rounded-3xl border border-white/8 bg-white/[0.025] px-6 py-16 text-center sm:px-10">
        <div className="mx-auto grid h-12 w-12 place-items-center rounded-full border border-white/10 bg-white/5 text-zinc-400">
          <Construction size={20} />
        </div>
        <p className="mt-6 text-xs font-bold uppercase tracking-[0.28em] text-red-500">{eyebrow}</p>
        <h1 className="mt-3 text-3xl font-semibold tracking-tight text-white sm:text-4xl">{title}</h1>
        <p className="mx-auto mt-4 max-w-xl text-sm leading-7 text-zinc-400">{description}</p>
      </div>
    </section>
  )
}

export default ComingSoonPage
