export default function Feedback({ error, message }) {
  if (error) return <p className="feedback error" role="alert">{error}</p>
  if (message) return <p className="feedback success" role="status">{message}</p>
  return null
}
