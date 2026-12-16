function PageHeader({ eyebrow, title, description, children }) {
  return (
    <div className="mb-8 flex flex-col gap-5 md:flex-row md:items-end md:justify-between">
      <div>
        <p className="flex items-center gap-2 text-[11px] font-bold uppercase tracking-[0.22em] text-red-400">
          <span aria-hidden="true" className="h-px w-6 bg-red-500" />
          {eyebrow}
        </p>
        <h1 className="mt-3 max-w-4xl text-balance text-3xl font-semibold tracking-tight text-white sm:text-4xl">{title}</h1>
        {description && <p className="mt-3 max-w-3xl text-sm leading-6 text-zinc-400">{description}</p>}
      </div>
      {children}
    </div>
  )
}

export default PageHeader
