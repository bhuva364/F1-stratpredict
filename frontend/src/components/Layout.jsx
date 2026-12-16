import { useRef, useState } from 'react'
import { Menu, X } from 'lucide-react'
import { Link, NavLink, Outlet } from 'react-router-dom'

const navigation = [
  { name: 'Dashboard', to: '/dashboard' },
  { name: 'Tyre Prediction', to: '/prediction' },
  { name: 'Pit-Stop Simulator', to: '/strategy' },
  { name: 'Comparison', to: '/comparison' },
  { name: 'Analytics', to: '/analytics' },
  { name: 'About', to: '/about' },
]

function Layout() {
  const [menuOpen, setMenuOpen] = useState(false)
  const menuButtonRef = useRef(null)

  function handleHeaderKeyDown(event) {
    if (event.key === 'Escape' && menuOpen) {
      setMenuOpen(false)
      menuButtonRef.current?.focus()
    }
  }

  return (
    <div className="min-h-screen text-zinc-100">
      <a
        href="#main-content"
        className="sr-only fixed left-4 top-4 z-[60] rounded-lg bg-white px-4 py-2 text-sm font-semibold text-zinc-950 focus:not-sr-only"
      >
        Skip to content
      </a>
      <header onKeyDown={handleHeaderKeyDown} className="sticky top-0 z-50 border-b border-white/8 bg-zinc-950/90 backdrop-blur-xl">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-5 lg:px-8">
          <Link to="/" onClick={() => setMenuOpen(false)} className="flex items-center gap-3" aria-label="F1 StratPredict home">
            <span className="grid h-9 w-9 place-items-center rounded-lg bg-red-600 text-sm font-black italic shadow-[0_0_24px_rgba(225,6,0,.25)]">
              F1
            </span>
            <span>
              <span className="block text-sm font-bold tracking-[0.18em] text-white">STRATPREDICT</span>
              <span className="block text-[9px] font-semibold uppercase tracking-[0.32em] text-zinc-500">Race intelligence</span>
            </span>
          </Link>

          <nav className="hidden items-center gap-1 lg:flex" aria-label="Main navigation">
            {navigation.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) => `relative rounded-md px-3 py-2 text-sm transition-colors ${
                  isActive ? 'bg-white/[0.045] text-white' : 'text-zinc-400 hover:bg-white/5 hover:text-white'
                }`}
              >
                {({ isActive }) => (
                  <>
                    {item.name}
                    <span
                      aria-hidden="true"
                      className={`absolute inset-x-3 bottom-0 h-0.5 rounded-full ${isActive ? 'bg-red-500' : ''}`}
                    />
                  </>
                )}
              </NavLink>
            ))}
          </nav>

          <button
            ref={menuButtonRef}
            type="button"
            className="grid h-11 w-11 place-items-center rounded-lg border border-white/10 text-zinc-300 transition-colors hover:border-white/20 hover:text-white lg:hidden"
            onClick={() => setMenuOpen((open) => !open)}
            aria-expanded={menuOpen}
            aria-controls="mobile-navigation"
            aria-label={menuOpen ? 'Close navigation' : 'Open navigation'}
          >
            {menuOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>

        <nav
          id="mobile-navigation"
          className={`${menuOpen ? 'block' : 'hidden'} border-t border-white/8 px-5 py-3 lg:hidden`}
          aria-label="Mobile navigation"
        >
          <div className="mx-auto grid max-w-7xl gap-1">
            {navigation.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setMenuOpen(false)}
                className={({ isActive }) =>
                  `rounded-md border-l-2 px-3 py-3 text-sm transition-colors ${
                    isActive ? 'border-red-500 bg-red-500/[0.08] text-white' : 'border-transparent text-zinc-300 hover:bg-white/[0.04] hover:text-white'
                  }`
                }
              >
                {item.name}
              </NavLink>
            ))}
          </div>
        </nav>
      </header>

      <main id="main-content" tabIndex="-1">
        <Outlet />
      </main>

      <footer className="border-t border-white/8 bg-black/20">
        <div className="mx-auto flex max-w-7xl flex-col gap-5 px-5 py-7 text-xs text-zinc-500 sm:flex-row sm:items-center sm:justify-between lg:px-8">
          <span className="text-sm">F1 StratPredict <span className="text-zinc-700">/</span> Academic Formula 1 analytics</span>
          <nav className="flex flex-wrap gap-x-5 gap-y-2" aria-label="Footer navigation">
            {navigation.slice(0, 5).map((item) => (
              <Link key={item.to} to={item.to} className="transition-colors hover:text-white">
                {item.name}
              </Link>
            ))}
          </nav>
          <span>React · FastAPI · Machine Learning</span>
        </div>
      </footer>
    </div>
  )
}

export default Layout
