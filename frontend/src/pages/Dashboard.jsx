import ComingSoonPage from '../components/ComingSoonPage'

function Dashboard() {
  return (
    <ComingSoonPage
      eyebrow="Analytics dashboard"
      title="Model and race overview"
      description="This page will load verified model metrics, tyre compounds, fuel scenarios, feature importance, and strategy summaries from the FastAPI backend."
    />
  )
}

export default Dashboard
