import { useState } from 'react'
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

  return (
    <div className="min-h-screen text-zinc-100">
      <header className="sticky top-0 z-50 border-b border-white/8 bg-zinc-950/90 backdrop-blur-xl">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-5 lg:px-8">
          <Link to="/" className="flex items-center gap-3" aria-label="F1 StratPredict home">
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
                className={({ isActive }) =>
                  `rounded-md px-3 py-2 text-sm transition ${
                    isActive ? 'bg-white/8 text-white' : 'text-zinc-400 hover:bg-white/5 hover:text-white'
                  }`
                }
              >
                {item.name}
              </NavLink>
            ))}
          </nav>

          <button
            type="button"
            className="grid h-10 w-10 place-items-center rounded-md border border-white/10 text-zinc-300 lg:hidden"
            onClick={() => setMenuOpen((open) => !open)}
            aria-expanded={menuOpen}
            aria-label="Toggle navigation"
          >
            {menuOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>

        {menuOpen && (
          <nav className="border-t border-white/8 px-5 py-3 lg:hidden" aria-label="Mobile navigation">
            <div className="mx-auto grid max-w-7xl gap-1">
              {navigation.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={() => setMenuOpen(false)}
                  className={({ isActive }) =>
                    `rounded-md px-3 py-3 text-sm ${isActive ? 'bg-red-600/15 text-red-400' : 'text-zinc-300'}`
                  }
                >
                  {item.name}
                </NavLink>
              ))}
            </div>
          </nav>
        )}
      </header>

      <main>
        <Outlet />
      </main>

      <footer className="border-t border-white/8">
        <div className="mx-auto flex max-w-7xl flex-col gap-3 px-5 py-8 text-sm text-zinc-500 sm:flex-row sm:items-center sm:justify-between lg:px-8">
          <span>F1 StratPredict · Academic Formula 1 analytics project</span>
          <span>React · FastAPI · Machine Learning</span>
        </div>
      </footer>
    </div>
  )
}

export default Layout
