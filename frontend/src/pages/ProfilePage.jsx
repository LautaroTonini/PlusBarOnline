import { useState } from 'react'
import { useAuth } from '../auth/context.js'
import Feedback from '../components/Feedback.jsx'
import FormFields from '../components/FormFields.jsx'
import { personalFields } from '../components/personalFields.js'

export default function ProfilePage() {
  const { user, authenticatedRequest, updateUser } = useAuth()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [formVersion, setFormVersion] = useState(0)

  async function save(event) {
    event.preventDefault()
    const data = Object.fromEntries(new FormData(event.currentTarget))
    setBusy(true)
    setError('')
    setMessage('')
    try {
      const updated = await authenticatedRequest('/api/v1/auth/me', { method: 'PUT', data })
      updateUser(updated)
      setFormVersion((previous) => previous + 1)
      setMessage('Tus datos se guardaron correctamente.')
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy(false)
    }
  }

  return <section className="panel" aria-labelledby="profile-title">
    <h2 id="profile-title">Datos personales</h2>
    <p className="muted">Actualizá tu nombre, correo electrónico y fecha de nacimiento.</p>
    <Feedback error={error} message={message} />
    <form onSubmit={save} aria-busy={busy}>
      <FormFields key={formVersion} fields={personalFields} defaults={user} disabled={busy} />
      <button className="button primary" type="submit" disabled={busy}>{busy ? 'Guardando…' : 'Guardar cambios'}</button>
    </form>
  </section>
}
