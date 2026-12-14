import { randomUUID } from 'node:crypto'
import { expect, test } from './fixtures.js'

const productsPath = '/api/v1/admin/products'
const money = new Intl.NumberFormat('es-AR', { style: 'currency', currency: 'ARS' })

function promotionDate(days) {
  return new Date(Date.now() + days * 24 * 60 * 60 * 1000).toISOString().slice(0, 16)
}

function catalogPath(name) {
  return `/catalogo?${new URLSearchParams({ q: name })}`
}

async function openCatalogProduct(page, name) {
  await page.getByRole('link', { name: 'Catálogo', exact: true }).click()
  await page.getByRole('searchbox', { name: 'Buscar por nombre' }).fill(name)
  await page.getByRole('button', { name: 'Aplicar filtros' }).click()
  return page.getByRole('article').filter({ has: page.getByRole('heading', { name, exact: true }) })
}

async function findProductRow(page, name) {
  const row = page.getByRole('listitem').filter({ has: page.getByRole('heading', { name, exact: true }) })
  const heading = page.getByRole('heading', { name: 'Administración de productos' })
  const loading = page.getByText('Cargando productos…')
  const next = page.getByRole('button', { name: 'Siguiente' })
  await expect(heading).toBeVisible()
  await expect(loading).toHaveCount(0)
  while (!(await row.count()) && await next.count() && await next.isEnabled()) {
    const oldPage = await page.getByRole('navigation', { name: 'Páginas de productos' }).innerText()
    await next.click()
    await expect(page.getByRole('navigation', { name: 'Páginas de productos' })).not.toHaveText(oldPage)
    await expect(loading).toHaveCount(0)
  }
  await expect(row).toBeVisible()
  return row
}

test('HU03 restringe la administración a administradores tanto en la UI como en la API', async ({
  page, account, loginAs, api, product, promotion,
}) => {
  const customer = await account()
  const item = await product()
  const offer = await promotion(item)
  const path = `${productsPath}/${item.id}`
  const offerPayload = {
    discount_percent: 25,
    starts_at: new Date(promotionDate(-1)).toISOString(),
    ends_at: new Date(promotionDate(1)).toISOString(),
  }
  await page.goto('/admin/productos')
  await expect(page).toHaveURL(/\/ingresar$/)
  await loginAs(customer)
  // Customers cannot see administration entry points in the authenticated UI.
  await expect(page.getByRole('link', { name: 'Administración', exact: true })).toHaveCount(0)
  await expect(page.getByRole('button', { name: 'Nuevo producto' })).toHaveCount(0)

  const headers = { Authorization: `Bearer ${customer.token}` }
  const calls = [
    ['GET', productsPath],
    ['POST', productsPath, { name: 'Operación denegada', brand: item.brand, category: item.category, price: '10.00', stock: 1, is_alcoholic: false }],
    ['PUT', path, { name: item.name, brand: item.brand, category: item.category, price: '1.00', is_alcoholic: false }],
    ['PUT', `${path}/status`, { is_active: false }],
    ['POST', `${path}/stock-adjustments`, { delta: 1 }],
    ['GET', `${path}/promotions`],
    ['POST', `${path}/promotions`, offerPayload],
    ['PUT', `${path}/promotions/${offer.id}`, offerPayload],
  ]
  expect((await api.get(productsPath)).status()).toBe(401)
  for (const [method, url, data] of calls) {
    const response = await api.fetch(url, { method, headers, data })
    expect(response.status(), `${method} ${url}`).toBe(403)
  }
})

test('HU03 administra la ficha, el precio, el inventario y la publicación de un producto', async ({
  page, admin, loginAs,
}) => {
  const name = `000 Alta ${randomUUID().slice(0, 8)}`
  const editedName = name.replace('Alta', 'Editado')
  await loginAs(admin)
  await page.getByRole('link', { name: 'Administración', exact: true }).click()
  await page.getByRole('button', { name: 'Nuevo producto' }).click()
  const create = page.getByRole('form', { name: 'Nuevo producto' })
  await create.getByLabel('Nombre', { exact: true }).fill(name)
  await create.getByLabel('Categoría').fill('Bebidas de prueba')
  await create.getByLabel('Marca').fill('Marca de prueba')
  await create.getByLabel('Precio en pesos argentinos').fill('800.00')
  await create.getByLabel('Stock inicial').fill('5')
  await create.getByLabel('Tipo de producto').selectOption({ label: 'Sin alcohol' })
  await create.getByRole('button', { name: 'Crear producto' }).click()
  await expect(page.getByText('Producto registrado.', { exact: true })).toBeVisible()

  let row = await findProductRow(page, name)
  await expect(row.getByText(`${money.format(800)} · Stock 5`)).toBeVisible()
  await row.getByRole('button', { name: 'Editar', exact: true }).click()
  const edit = page.getByRole('form', { name: 'Editar producto' })
  await edit.getByLabel('Nombre', { exact: true }).fill(editedName)
  await edit.getByLabel('Precio en pesos argentinos').fill('920.50')
  await edit.getByRole('button', { name: 'Guardar cambios' }).click()
  await expect(page.getByText('Producto actualizado.', { exact: true })).toBeVisible()

  row = await findProductRow(page, editedName)
  await expect(row.getByText(`${money.format(920.5)} · Stock 5`)).toBeVisible()
  await row.getByRole('button', { name: 'Ajustar stock' }).click()
  const stock = page.getByRole('form', { name: 'Ajustar stock' })
  await stock.getByLabel('Cantidad').fill('2')
  await stock.getByRole('button', { name: 'Registrar ajuste' }).click()
  await expect(page.getByText('Stock actualizado.', { exact: true })).toBeVisible()
  await expect(row.getByText(/Stock 7$/)).toBeVisible()

  await row.getByRole('button', { name: 'Ajustar stock' }).click()
  await stock.getByLabel('Movimiento').selectOption({ label: 'Reducción' })
  await stock.getByLabel('Cantidad').fill('8')
  const rejected = page.waitForResponse(response =>
    response.url().includes('/stock-adjustments') && response.request().method() === 'POST')
  await stock.getByRole('button', { name: 'Registrar ajuste' }).click()
  expect((await rejected).status()).toBe(409)
  await expect(stock.getByRole('alert')).toHaveText('El ajuste dejaría el stock fuera del rango permitido.')
  await stock.getByRole('button', { name: 'Cancelar' }).click()
  await expect(row.getByText(/Stock 7$/)).toBeVisible()

  await row.getByRole('button', { name: 'Desactivar' }).click()
  await expect(page.getByText('Producto desactivado.', { exact: true })).toBeVisible()
  await expect(row.getByText('Inactivo', { exact: true })).toBeVisible()
  await page.goto(catalogPath(editedName))
  await expect(page.getByRole('status')).toHaveText('No encontramos productos para estos filtros.')
})

test('HU03 crea y edita descuento y vigencia de una promoción desde el panel', async ({
  page, admin, loginAs, product,
}) => {
  const item = await product({ name: `000 Promoción ${randomUUID().slice(0, 8)}`, price: '1000.00' })
  await loginAs(admin)
  await page.getByRole('link', { name: 'Administración', exact: true }).click()
  const row = await findProductRow(page, item.name)
  await row.getByRole('button', { name: 'Promociones', exact: true }).click()
  const create = page.getByRole('form', { name: 'Nueva promoción' })
  await create.getByLabel('Descuento (%)', { exact: true }).fill('20')
  await create.getByLabel('Inicio (hora local)').fill(promotionDate(-1))
  await create.getByLabel('Fin (hora local)').fill(promotionDate(1))
  await create.getByRole('button', { name: 'Crear promoción' }).click()
  await expect(page.getByText('Promoción registrada.', { exact: true })).toBeVisible()

  const card = await openCatalogProduct(page, item.name)
  await expect(card.getByText('−20%', { exact: true })).toBeVisible()
  await expect(card.getByText(money.format(800), { exact: true })).toBeVisible()

  await page.getByRole('link', { name: 'Administración', exact: true }).click()
  await (await findProductRow(page, item.name)).getByRole('button', { name: 'Promociones', exact: true }).click()
  await create.getByRole('button', { name: 'Editar promoción' }).click()
  const edit = page.getByRole('form', { name: 'Editar promoción' })
  await expect(edit.getByLabel('Descuento (%)', { exact: true })).toHaveValue('20')
  await edit.getByLabel('Descuento (%)', { exact: true }).fill('35')
  const newEnd = promotionDate(2)
  await edit.getByLabel('Fin (hora local)').fill(newEnd)
  const responsePromise = page.waitForResponse(response =>
    /\/promotions\/\d+$/.test(response.url()) && response.request().method() === 'PUT')
  await edit.getByRole('button', { name: 'Guardar promoción' }).click()
  const response = await responsePromise
  expect(response.status()).toBe(200)
  const saved = await response.json()
  expect(saved.discount_percent).toBe(35)
  expect(Date.parse(saved.ends_at)).toBe(await page.evaluate(end => Date.parse(end), newEnd))
  await expect(page.getByText('Promoción actualizada.', { exact: true })).toBeVisible()

  await openCatalogProduct(page, item.name)
  await expect(card.getByText('−35%', { exact: true })).toBeVisible()
  await expect(card.getByText(money.format(650), { exact: true })).toBeVisible()
})
