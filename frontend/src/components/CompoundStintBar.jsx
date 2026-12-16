const compoundStyles = {
  SOFT: 'border-red-400/30 bg-red-500/15 text-red-100',
  MEDIUM: 'border-amber-300/30 bg-amber-400/15 text-amber-100',
  HARD: 'border-zinc-300/25 bg-zinc-100/10 text-zinc-100',
}

function CompoundStintBar({ compounds, stintLengths, label }) {
  const sequence = Array.isArray(compounds) ? compounds : compounds.split(' → ')
  const description = sequence.map((compound, index) => `${compound}, ${stintLengths[index]} laps`).join('; ')

  return (
    <div
      className="flex min-w-0 overflow-hidden rounded-lg border border-white/10 bg-zinc-950/70"
      role="img"
      aria-label={`${label}: ${description}`}
    >
      {sequence.map((compound, index) => (
        <div
          key={`${compound}-${index}`}
          className={`flex min-w-0 flex-col justify-center border-r border-white/10 px-2.5 py-2 last:border-r-0 sm:px-3 ${compoundStyles[compound] ?? 'bg-white/10 text-white'}`}
          style={{ flex: `${stintLengths[index]} 1 0%` }}
          title={`${compound}, ${stintLengths[index]} laps`}
          aria-hidden="true"
        >
          <span className="truncate text-[10px] font-bold tracking-[0.1em] sm:text-xs">{compound}</span>
          <span className="mt-0.5 truncate text-[10px] text-white/70">{stintLengths[index]} laps</span>
        </div>
      ))}
    </div>
  )
}

export default CompoundStintBar
