import { randomUUID } from 'node:crypto'
import { expect, test as base } from '@playwright/test'

const apiURL = `http://127.0.0.1:${process.env.E2E_API_PORT || '18081'}`
const prefix = '/api/v1'

export function headers(account) {
  return { Authorization: `Bearer ${account.token}` }
}

function identity(overrides = {}) {
  return {
    first_name: 'Ana',
    last_name: 'Pruebas',
    birth_date: '1990-01-01',
    email: `plusbar-e2e-${randomUUID()}@example.org`,
    password: `PlusBar!${randomUUID()}`,
    ...overrides,
  }
}

async function checkedJson(response, status) {
  expect(response.status(), response.url()).toBe(status)
  return response.json()
}

function control(api, account, action) {
  return api.post(`/__e2e/users/${account.id}/${action}`, {
    headers: { 'X-E2E-Control': process.env.E2E_CONTROL_KEY },
  })
}

export const test = base.extend({
  api: async ({ playwright }, provide) => {
    const api = await playwright.request.newContext({ baseURL: apiURL })
    await provide(api)
    await api.dispose()
  },
  identity: async ({}, provide) => { // eslint-disable-line no-empty-pattern
    await provide(identity)
  },
  account: async ({ api }, provide) => {
    await provide(async (overrides = {}) => {
      const data = identity(overrides)
      const registered = await api.post(`${prefix}/auth/register`, { data })
      const { id } = await checkedJson(registered, 201)
      const login = await api.post(`${prefix}/auth/login`, {
        data: { email: data.email, password: data.password },
      })
      const { access_token: token } = await checkedJson(login, 200)
      return { id, token, ...data }
    })
  },
  admin: async ({ account, api }, provide) => {
    const admin = await account()
    await checkedJson(await control(api, admin, 'admin'), 200)
    await provide(admin)
  },
  expiredToken: async ({ api }, provide) => {
    await provide(async (account) => {
      const { token } = await checkedJson(await control(api, account, 'expired-token'), 200)
      return token
    })
  },
  loginAs: async ({ page }, provide) => {
    await provide(async (account, targetPage = page) => {
      await targetPage.goto('/ingresar')
      await targetPage.getByLabel('Correo electrónico').fill(account.email)
      await targetPage.getByLabel('Contraseña', { exact: true }).fill(account.password)
      await targetPage.getByRole('button', { name: 'Iniciar sesión' }).click()
      await expect(targetPage).toHaveURL(/\/cuenta$/)
    })
  },
  product: async ({ admin, api }, provide) => {
    await provide(async (overrides = {}) => checkedJson(await api.post(`${prefix}/admin/products`, {
      headers: headers(admin),
      data: {
        name: `Tónica E2E ${randomUUID()}`,
        brand: 'Marca E2E',
        category: 'Bebidas E2E',
        description: 'Agua tónica de prueba',
        price: '1200.00',
        stock: 8,
        is_active: true,
        is_alcoholic: false,
        image_url: '/catalog-placeholders/sin-alcohol.png',
        ...overrides,
      },
    }), 201))
  },
  promotion: async ({ admin, api }, provide) => {
    await provide(async (product, overrides = {}) => {
      const hour = 3_600_000
      return checkedJson(await api.post(`${prefix}/admin/products/${product.id}/promotions`, {
        headers: headers(admin),
        data: {
          discount_percent: 20,
          starts_at: new Date(Date.now() - hour).toISOString(),
          ends_at: new Date(Date.now() + hour).toISOString(),
          ...overrides,
        },
      }), 201)
    })
  },
  address: async ({ api }, provide) => {
    await provide(async (account, overrides = {}) => checkedJson(await api.post(`${prefix}/users/me/addresses`, {
      headers: headers(account),
      data: {
        label: 'Casa de prueba', street: 'Avenida de Prueba', number: '125',
        city: 'Buenos Aires', province: 'Buenos Aires', postal_code: '1001', country: 'Argentina',
        ...overrides,
      },
    }), 201))
  },
  configureChat: async ({ page }, provide) => {
    await provide(async ({ mode = 'selection' } = {}) => {
      const id = randomUUID()
      await page.route(`${apiURL}/api/v1/chat/messages`, async (route) => {
        const url = new URL(route.request().url())
        url.searchParams.set('e2e_client', id)
        url.searchParams.set('e2e_gemini', mode)
        await route.continue({ url: url.href })
      })
    })
  },
})

export { expect }
