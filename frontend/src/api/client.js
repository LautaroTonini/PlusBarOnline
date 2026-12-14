const apiUrl = (import.meta.env?.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '')

const fieldNames = {
  first_name: 'Nombre', last_name: 'Apellido', email: 'Correo', password: 'Contraseña',
  birth_date: 'Fecha de nacimiento', label: 'Nombre de la dirección', street: 'Calle',
  number: 'Número', unit: 'Piso o departamento', city: 'Localidad', province: 'Provincia',
  postal_code: 'Código postal', country: 'País',
}

export function describeError(status, detail) {
  if (status === 422 && Array.isArray(detail)) {
    return detail.map(({ loc, msg }) => {
      const name = fieldNames[loc?.at(-1)]
      return name ? `${name} — ${msg.replace(/^Value error, /, '')}` : 'Revisá los datos ingresados.'
    }).join(' ')
  }
  if (status >= 500) return 'El servicio no está disponible en este momento.'
  return typeof detail === 'string' ? detail : 'No se pudo completar la solicitud.'
}

export class ApiError extends Error {
  constructor(status, message, retryAfter = null) {
    super(message)
    this.status = status
    this.retryAfter = retryAfter
  }
}

export async function request(path, { method = 'GET', data, token, signal } = {}) {
  const headers = { Accept: 'application/json' }
  if (data !== undefined) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`
  let response
  try {
    response = await fetch(`${apiUrl}${path}`, {
      method, headers, body: data === undefined ? undefined : JSON.stringify(data), signal,
      cache: 'no-store', redirect: 'error',
    })
  } catch (error) {
    if (signal?.aborted) throw error
    throw new ApiError(0, 'No se pudo conectar con PlusBar. Intentá nuevamente.')
  }
  if (response.status === 204) return
  const body = await response.json().catch(() => null)
  if (!response.ok) {
    throw new ApiError(response.status, describeError(response.status, body?.detail), response.headers.get('Retry-After'))
  }
  if (body === null) throw new ApiError(0, 'El servidor devolvió una respuesta inesperada.')
  return body
}
