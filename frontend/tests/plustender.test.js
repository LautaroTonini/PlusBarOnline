import assert from 'node:assert/strict'
import { test } from 'node:test'
import { fileURLToPath } from 'node:url'
import react from '@vitejs/plugin-react'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router'
import { createServer } from 'vite'
import { ApiError, request } from '../src/api/client.js'

test('PlusTender está disponible para invitados y clientes en las rutas comerciales', async (t) => {
  const root = fileURLToPath(new URL('..', import.meta.url))
  const vite = await createServer({ root, configFile: false, plugins: [react()], server: { middlewareMode: true, ws: false } })
  t.after(() => vite.close())
  const [{ default: App }, { AuthContext }] = await Promise.all([
    vite.ssrLoadModule('/src/App.jsx'),
    vite.ssrLoadModule('/src/auth/context.js'),
  ])

  const routes = [
    { path: '/' },
    { path: '/catalogo' },
    { path: '/ingresar' },
    { path: '/carrito', user: { id: 1, birth_date: '1995-05-10' } },
  ]
  for (const { path, user } of routes) {
    const markup = renderToStaticMarkup(createElement(MemoryRouter, { initialEntries: [path] },
      createElement(AuthContext.Provider, { value: { user } }, createElement(App)),
    ))
    const launchers = markup.match(/<button[^>]*\bchat-launcher\b[^>]*>[\s\S]*?<\/button>/g) ?? []
    assert.equal(launchers.length, 1, path)
    assert.match(launchers[0], /PlusTender/)
    assert.match(launchers[0], /aria-expanded="false"/)
    assert.doesNotMatch(markup, /\bclass="chat-window"/)
  }
})

test('el cliente conserva Retry-After para que PlusTender pueda esperar antes de reintentar', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => Response.json(
    { detail: 'Probá de nuevo en unos segundos.' },
    { status: 429, headers: { 'Retry-After': '23' } },
  ))
  await assert.rejects(
    request('/api/v1/chat/messages', { method: 'POST', data: { message: 'Busco tónica' } }),
    (error) => error instanceof ApiError && error.status === 429 && error.retryAfter === '23',
  )
  assert.equal(fetch.mock.callCount(), 1)
})
