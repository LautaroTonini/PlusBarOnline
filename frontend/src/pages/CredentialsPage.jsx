import { useState } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router'
import { request } from '../api/client.js'
import { useAuth } from '../auth/context.js'
import { isRegistrationPasswordValid, passwordHint } from '../auth/registrationPassword.js'
import Feedback from '../components/Feedback.jsx'
import FormFields from '../components/FormFields.jsx'
import { personalFields } from '../components/personalFields.js'

export default function CredentialsPage({ register = false }) {
  const { user, notice, signIn } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  if (user) return <Navigate to="/cuenta" replace />

  async function submit(event) {
    event.preventDefault()
    const data = Object.fromEntries(new FormData(event.currentTarget))
    if (register && !isRegistrationPasswordValid(data.password)) {
      setError(passwordHint)
      return
    }
    setBusy(true)
    setError('')
    try {
      if (register) {
        await request('/api/v1/auth/register', { method: 'POST', data })
        navigate('/ingresar', { replace: true, state: { registered: true } })
      } else {
        await signIn(data)
        navigate('/cuenta', { replace: true })
      }
    } catch (failure) {
      setError(failure.status === 404 && register
        ? 'No se encontró la ruta de registro. Revisá la URL de la API.'
        : failure.message)
    } finally {
      setBusy(false)
    }
  }

  const title = register ? 'Crear cuenta' : 'Iniciar sesión'
  const password = {
    name: 'password', label: 'Contraseña', type: 'password', wide: true, maxLength: 256,
    autoComplete: register ? 'new-password' : 'current-password',
    'aria-describedby': register ? 'registration-password-hint' : undefined,
  }
  const fields = register ? [...personalFields, password] : [personalFields[2], password]

  return <section className="panel auth-panel" aria-labelledby="credentials-title">
    <h1 id="credentials-title">{title}</h1>
    {register && <p className="muted" id="registration-password-hint">El registro requiere 18 años cumplidos. {passwordHint}</p>}
    <Feedback error={error} message={register ? '' : (location.state?.registered ? 'Cuenta creada. Ya podés iniciar sesión.' : notice)} />
    <form onSubmit={submit} aria-busy={busy}>
      <FormFields fields={fields} disabled={busy} />
      <button className="button primary" type="submit" disabled={busy}>{busy ? 'Procesando…' : title}</button>
    </form>
    <p className="auth-switch">
      {register ? '¿Ya tenés cuenta? ' : '¿Todavía no tenés cuenta? '}
      <Link to={register ? '/ingresar' : '/registro'}>{register ? 'Iniciar sesión' : 'Crear cuenta'}</Link>
    </p>
  </section>
}
