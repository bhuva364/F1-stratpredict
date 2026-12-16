import ComingSoonPage from '../components/ComingSoonPage'

function Prediction() {
  return (
    <ComingSoonPage
      eyebrow="Tyre prediction"
      title="Lap-time change estimator"
      description="The prediction form will validate race inputs and call the trained pipeline. Its output represents relative lap-time change, not absolute lap time."
    />
  )
}

export default Prediction
