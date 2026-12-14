import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import { checkBackendHealth } from '../api/health.js'
import { useAuth } from '../auth/context.js'

const messages = {
  checking: 'Comprobando la conexión…',
  online: 'Backend conectado',
  offline: 'No se pudo conectar con el backend',
}

export default function HomePage() {
  const { user } = useAuth()
  const [status, setStatus] = useState('checking')

  useEffect(() => {
    const request = new AbortController()
    const signal = AbortSignal.any([request.signal, AbortSignal.timeout(5000)])

    checkBackendHealth(signal)
      .then(() => setStatus('online'))
      .catch(() => {
        if (!request.signal.aborted) {
          setStatus('offline')
        }
      })

    return () => request.abort()
  }, [])

  return (
    <section className="welcome panel" aria-labelledby="welcome-title">
      <h1 id="welcome-title">Tu cuenta en<br />PlusBar Online</h1>
      <p>Consultá tus datos personales y administrá tus direcciones.</p>
      <div className="actions">
        {user ? <Link to="/cuenta" className="button primary">Ir a mi cuenta</Link> : <>
          <Link to="/registro" className="button primary">Crear cuenta</Link>
          <Link to="/ingresar" className="button secondary">Iniciar sesión</Link>
        </>}
      </div>
      <p className="service-status" role="status"><span className={status} aria-hidden="true" />{messages[status]}</p>
    </section>
  )
}
