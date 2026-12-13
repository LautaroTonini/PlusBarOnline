import { useEffect, useState } from 'react'
import { checkBackendHealth } from '../api/health.js'

const messages = {
  checking: 'Comprobando la conexión…',
  online: 'Backend conectado',
  offline: 'No se pudo conectar con el backend',
}

export default function HomePage() {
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
    <>
      <h1>PlusBar Online</h1>
      <section aria-labelledby="backend-status-title">
        <h2 id="backend-status-title">Estado del backend</h2>
        <p role="status">{messages[status]}</p>
      </section>
    </>
  )
}
