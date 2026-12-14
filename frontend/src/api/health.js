import { request } from './client.js'

export async function checkBackendHealth(signal) {
  const response = await request('/api/health', { signal })

  if (response.status !== 'ok') {
    throw new Error('El backend no respondió correctamente')
  }
}
