const apiUrl = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '')

export async function checkBackendHealth(signal) {
  const response = await fetch(`${apiUrl}/api/health`, { signal, cache: 'no-store' })

  if (!response.ok || (await response.json()).status !== 'ok') {
    throw new Error('El backend no respondió correctamente')
  }
}
