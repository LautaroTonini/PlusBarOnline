import assert from 'node:assert/strict'
import test from 'node:test'
import { ApiError, describeError, request } from '../src/api/client.js'

test('muestra los errores de validación sin incluir los valores enviados', () => {
  assert.equal(describeError(422, [{ loc: ['body', 'birth_date'], msg: 'Value error, Debes tener al menos 18 años', input: 'dato privado' }]),
    'Fecha de nacimiento — Debes tener al menos 18 años')
  assert.equal(describeError(500, 'diagnóstico interno'), 'El servicio no está disponible en este momento.')
})

test('envía Bearer solo en solicitudes autenticadas y acepta una baja sin contenido', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => new Response(null, { status: 204 }))
  await request('/api/v1/users/me/addresses/1', { method: 'DELETE', token: 'token-de-prueba' })
  await request('/api/health')
  assert.equal(fetch.mock.calls[0].arguments[1].headers.Authorization, 'Bearer token-de-prueba')
  assert.equal('Authorization' in fetch.mock.calls[1].arguments[1].headers, false)
  assert.equal(fetch.mock.calls[0].arguments[1].cache, 'no-store')
})

test('propaga el 401 para cerrar una sesión inválida', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => Response.json({ detail: 'Token inválido o expirado' }, { status: 401 }))
  await assert.rejects(request('/api/v1/auth/me'), (error) => error instanceof ApiError && error.status === 401)
})
