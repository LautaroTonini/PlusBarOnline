import { test, expect } from './fixtures.js'

const registrationPath = '/api/v1/auth/register'
const profilePath = '/api/v1/auth/me'
const addressesPath = '/api/v1/users/me/addresses'
const sessionNotice = 'Tu sesión venció. Volvé a iniciar sesión.'

function bearer(token) {
  return { Authorization: `Bearer ${token}` }
}

function registerData({ first_name, last_name, email, birth_date, password }) {
  return { first_name, last_name, email, birth_date, password }
}

async function fillPersonalData(form, person) {
  await form.getByLabel('Nombre', { exact: true }).fill(person.first_name)
  await form.getByLabel('Apellido', { exact: true }).fill(person.last_name)
  await form.getByLabel('Correo electrónico').fill(person.email)
  await form.getByLabel('Fecha de nacimiento').fill(person.birth_date)
}

async function completeRegistrationForm(page, person) {
  await page.goto('/registro')
  const form = page.locator('main form')
  await fillPersonalData(form, person)
  await form.getByLabel('Contraseña').fill(person.password)
  return form
}

async function submitRegistration(page, form) {
  const [response] = await Promise.all([
    page.waitForResponse((response) => new URL(response.url()).pathname === registrationPath
      && response.request().method() === 'POST'),
    form.getByRole('button', { name: 'Crear cuenta' }).click(),
  ])
  return response
}

async function loginThroughForm(page, { email, password }) {
  await page.goto('/ingresar')
  const form = page.locator('main form')
  await form.getByLabel('Correo electrónico').fill(email)
  await form.getByLabel('Contraseña').fill(password)
  await form.getByRole('button', { name: 'Iniciar sesión' }).click()
  await expect(page).toHaveURL(/\/cuenta$/)
  await expect(page.getByRole('heading', { name: 'Mi cuenta' })).toBeVisible()
}

test.describe('HU01 — Gestión de usuarios', () => {
  test('registra una cuenta adulta, inicia sesión y conserva la sesión al navegar', async ({ page, identity }) => {
    const person = await identity()
    const form = await completeRegistrationForm(page, person)
    const registration = await submitRegistration(page, form)
    expect(registration.status()).toBe(201)
    await expect(page.getByRole('status')).toHaveText('Cuenta creada. Ya podés iniciar sesión.')

    await loginThroughForm(page, person)
    await expect(page.getByLabel('Correo electrónico')).toHaveValue(person.email)

    const navigation = page.getByRole('navigation', { name: 'Navegación principal' })
    await navigation.getByRole('link', { name: 'Catálogo' }).click()
    await expect(page).toHaveURL(/\/catalogo$/)
    await navigation.getByRole('link', { name: 'Mi cuenta' }).click()
    await expect(page.getByLabel('Correo electrónico')).toHaveValue(person.email)

    await navigation.getByRole('button', { name: 'Cerrar sesión' }).click()
    await expect(page).toHaveURL(/\/ingresar$/)
    await expect(page.getByRole('status')).toHaveText('Cerraste sesión.')
    await page.goto('/cuenta')
    await expect(page).toHaveURL(/\/ingresar$/)
  })

  test('rechaza una dirección de correo duplicada aunque cambie de mayúsculas', async ({ page, account }) => {
    const person = await account()
    const form = await completeRegistrationForm(page, { ...person, email: person.email.toUpperCase() })
    const registration = await submitRegistration(page, form)
    expect(registration.status()).toBe(409)
    await expect(page.getByRole('alert')).toHaveText('El correo electrónico ya está registrado')
    await expect(page).toHaveURL(/\/registro$/)
  })

  test('rechaza el registro de una persona menor de 18 años', async ({ page, identity }) => {
    const currentYear = new Date().getUTCFullYear()
    const person = await identity({ birth_date: `${currentYear - 10}-01-01` })
    const form = await completeRegistrationForm(page, person)
    expect((await submitRegistration(page, form)).status()).toBe(422)
    await expect(page.getByRole('alert')).toHaveText(/Fecha de nacimiento.*18 años/)
    await expect(page).toHaveURL(/\/registro$/)
  })

  for (const { description, password } of [
    { description: 'menos de ocho caracteres', password: 'Abcd12!' },
    { description: 'sin un carácter especial', password: 'Letras1234' },
    { description: 'sin letras', password: '1234567!' },
    { description: 'más de 128 caracteres', password: `${'A'.repeat(128)}!` },
  ]) {
    test(`rechaza una contraseña ${description} en la interfaz y en la API`, async ({ page, api, identity }) => {
      const person = await identity({ password })
      const form = await completeRegistrationForm(page, person)
      await form.getByRole('button', { name: 'Crear cuenta' }).click()
      await expect(page.getByRole('alert')).toHaveText(/Usá entre 8 y 128 caracteres/)
      await expect(page).toHaveURL(/\/registro$/)

      const rejected = await api.post(registrationPath, { data: registerData(person) })
      expect(rejected.status()).toBe(422)
      expect((await rejected.json()).detail.map(({ loc }) => loc.at(-1))).toContain('password')
    })
  }

  test('descarta la sesión en memoria al recargar y protege las rutas privadas', async ({ page, account }) => {
    const person = await account()
    await loginThroughForm(page, person)
    await page.reload()
    await expect(page).toHaveURL(/\/ingresar$/)

    for (const path of ['/cuenta/direcciones', '/carrito', '/pedidos']) {
      await page.goto(path)
      await expect(page).toHaveURL(/\/ingresar$/)
      await expect(page.getByRole('heading', { name: 'Iniciar sesión' })).toBeVisible()
    }
  })

  test('finaliza la sesión al vencer y la API rechaza un JWT expirado', async ({ page, account, api, expiredToken }) => {
    const person = await account()
    await page.clock.install()
    const login = page.waitForResponse((response) => new URL(response.url()).pathname === '/api/v1/auth/login'
      && response.request().method() === 'POST')
    await loginThroughForm(page, person)
    const { expires_in: expiresIn } = await (await login).json()
    await page.clock.fastForward(expiresIn * 1000 + 1000)
    await expect(page).toHaveURL(/\/ingresar$/)
    await expect(page.getByRole('status')).toHaveText(sessionNotice)

    const token = await expiredToken(person)
    const expired = await api.get(profilePath, { headers: bearer(token) })
    expect(expired.status()).toBe(401)
    expect((await expired.json()).detail).toBe('Token inválido o expirado')
  })

  test('edita los datos personales y recupera los cambios en otra sesión', async ({ page, account, identity }) => {
    const person = await account()
    const updated = await identity({ first_name: 'Irene', last_name: 'Pérez', birth_date: '1994-03-22' })
    await loginThroughForm(page, person)
    const form = page.locator('main form')
    await fillPersonalData(form, updated)
    await form.getByRole('button', { name: 'Guardar cambios' }).click()
    await expect(page.getByRole('status')).toHaveText('Tus datos se guardaron correctamente.')
    await expect(page.getByText('Irene Pérez', { exact: true })).toBeVisible()

    await page.getByRole('button', { name: 'Cerrar sesión' }).click()
    await loginThroughForm(page, { ...updated, password: person.password })
    await expect(page.getByLabel('Nombre', { exact: true })).toHaveValue(updated.first_name)
    await expect(page.getByLabel('Apellido')).toHaveValue(updated.last_name)
    await expect(page.getByLabel('Correo electrónico')).toHaveValue(updated.email)
    await expect(page.getByLabel('Fecha de nacimiento')).toHaveValue(updated.birth_date)
  })

  test('agrega, edita y elimina una dirección propia desde la cuenta', async ({ page, account }) => {
    await loginThroughForm(page, await account())
    await page.getByRole('link', { name: 'Mis direcciones' }).click()
    await expect(page.getByText('Todavía no guardaste ninguna dirección.')).toBeVisible()
    await page.getByRole('button', { name: 'Agregar dirección' }).click()

    const form = page.locator('main form')
    await form.getByLabel('Nombre de la dirección').fill('Casa')
    await form.getByLabel('Calle').fill('San Martín')
    await form.getByLabel('Número', { exact: true }).fill('123')
    await form.getByLabel('Piso o departamento (opcional)').fill('2 A')
    await form.getByLabel('Localidad').fill('Córdoba')
    await form.getByLabel('Provincia').fill('Córdoba')
    await form.getByLabel('Código postal').fill('X5000')
    await expect(form.getByLabel('País')).toHaveValue('Argentina')
    await form.getByRole('button', { name: 'Guardar dirección' }).click()
    await expect(page.getByRole('status')).toHaveText('Dirección agregada.')

    const original = page.getByRole('listitem').filter({ has: page.getByRole('heading', { name: 'Casa' }) })
    await expect(original.getByText('San Martín 123, 2 A')).toBeVisible()
    await original.getByRole('button', { name: 'Editar' }).click()
    await form.getByLabel('Nombre de la dirección').fill('Oficina')
    await form.getByLabel('Número', { exact: true }).fill('456')
    await form.getByRole('button', { name: 'Guardar dirección' }).click()
    await expect(page.getByRole('status')).toHaveText('Dirección actualizada.')
    await expect(page.getByRole('heading', { name: 'Casa' })).toHaveCount(0)
    await expect(page.getByText('San Martín 456, 2 A')).toBeVisible()

    const updated = page.getByRole('listitem').filter({ has: page.getByRole('heading', { name: 'Oficina' }) })
    await updated.getByRole('button', { name: 'Eliminar' }).click()
    await updated.getByRole('button', { name: 'Confirmar eliminación' }).click()
    await expect(page.getByRole('status')).toHaveText('Dirección eliminada.')
    await expect(page.getByText('Todavía no guardaste ninguna dirección.')).toBeVisible()
  })

  test('impide a otro usuario leer, editar o eliminar una dirección ajena', async ({ account, address, api }) => {
    const owner = await account()
    const other = await account()
    const saved = await address(owner)
    const path = `${addressesPath}/${saved.id}`
    const headers = bearer(other.token)
    const { id, ...data } = saved
    expect(id).toBeGreaterThan(0)
    expect((await api.get(path, { headers })).status()).toBe(404)
    expect((await api.put(path, { headers, data: { ...data, label: 'Otra dirección' } })).status()).toBe(404)
    expect((await api.delete(path, { headers })).status()).toBe(404)
    const ownAddress = await api.get(path, { headers: bearer(owner.token) })
    expect(ownAddress.status()).toBe(200)
    expect((await ownAddress.json()).label).toBe(saved.label)
  })
})
