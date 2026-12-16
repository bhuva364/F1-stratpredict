import api from '../lib/api'

export async function getDashboardSummary() {
  const { data } = await api.get('/api/dashboard/summary')
  return data
}

export async function predictTyrePerformance(input) {
  const { data } = await api.post('/api/predict', input)
  return data
}

export async function optimizeStrategy(input) {
  const { data } = await api.post('/api/strategy/optimize', input)
  return data
}

export async function getActualComparison() {
  const { data } = await api.get('/api/strategy/actual-comparison')
  return data
}

export async function getFeatureImportance() {
  const { data } = await api.get('/api/analytics/feature-importance')
  return data
}

export async function getTyreCurves() {
  const { data } = await api.get('/api/analytics/tyre-curves')
  return data
}
