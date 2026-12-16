import { lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'

const Home = lazy(() => import('./pages/Home'))
const Dashboard = lazy(() => import('./pages/Dashboard'))
const Prediction = lazy(() => import('./pages/Prediction'))
const Strategy = lazy(() => import('./pages/Strategy'))
const Comparison = lazy(() => import('./pages/Comparison'))
const Analytics = lazy(() => import('./pages/Analytics'))
const About = lazy(() => import('./pages/About'))

function App() {
  return (
    <Suspense fallback={<div className="grid min-h-[60vh] place-items-center text-sm text-zinc-400" role="status">Loading page…</div>}>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="prediction" element={<Prediction />} />
          <Route path="strategy" element={<Strategy />} />
          <Route path="comparison" element={<Comparison />} />
          <Route path="analytics" element={<Analytics />} />
          <Route path="about" element={<About />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </Suspense>
  )
}

export default App
