import { formatCatalogPrice } from '../src/api/catalog.js'
import { test, expect } from './fixtures.js'

function catalog(page) {
  const products = page.getByRole('region', { name: 'Productos' })
  return {
    filters: page.getByRole('form', { name: 'Filtros del catálogo' }),
    headings: products.getByRole('heading', { level: 2 }),
    card: ({ name }) => products.getByRole('article').filter({
      has: page.getByRole('heading', { name, exact: true }),
    }),
  }
}

function applyFilters(filters) {
  return filters.getByRole('button', { name: 'Aplicar filtros' }).click()
}

function dateWithOffset(days) {
  return new Date(Date.now() + days * 86_400_000).toISOString()
}

test('el catálogo público busca productos disponibles y agotados y oculta los desactivados', async ({ page, product }) => {
  const prefix = `Catálogo público ${crypto.randomUUID()}`
  const imageUrl = '/catalog-placeholders/cervezas.png'
  const [available, soldOut, inactive] = await Promise.all([
    product({ name: `${prefix} A Disponible`, stock: 3, image_url: imageUrl }),
    product({ name: `${prefix} B Agotado`, stock: 0 }),
    product({ name: `${prefix} C Desactivado`, is_active: false, stock: 3 }),
  ])
  await product({ name: `Otro producto ${crypto.randomUUID()}` })

  await page.goto('/')
  await page.getByRole('navigation', { name: 'Navegación principal' })
    .getByRole('link', { name: 'Catálogo' }).click()
  await expect(page.getByRole('heading', { name: 'Catálogo', exact: true })).toBeVisible()

  const { filters, headings, card } = catalog(page)
  await filters.getByRole('searchbox', { name: 'Buscar por nombre' }).fill(prefix.toLowerCase())
  await applyFilters(filters)

  await expect(headings).toHaveText([available.name, soldOut.name])
  await expect(card(inactive)).toHaveCount(0)
  await expect(card(available).getByText('Disponible', { exact: true })).toBeVisible()
  await expect(card(available).getByRole('link', { name: 'Ingresar para comprar' })).toHaveAttribute('href', '/ingresar')

  const image = card(available).locator('img')
  await expect(image).toHaveAttribute('src', imageUrl)
  await image.scrollIntoViewIfNeeded()
  await expect.poll(() => image.evaluate((element) => element.naturalWidth)).toBeGreaterThan(0)

  await expect(card(soldOut).getByText('Sin stock', { exact: true })).toBeVisible()
  await expect(card(soldOut).getByRole('link', { name: 'Ingresar para comprar' })).toHaveCount(0)
})

test('categoría, marca y rango de precio filtran los resultados públicos', async ({ page, product, promotion }) => {
  const key = crypto.randomUUID()
  const prefix = `Filtros ${key}`
  const category = `Categoría ${key}`
  const brand = `Marca ${key}`
  const [cheap, discounted, expensive, otherBrand, otherCategory] = await Promise.all([
    product({ name: `${prefix} A Económico`, category, brand, price: 80 }),
    product({ name: `${prefix} B Con descuento`, category, brand, price: 130 }),
    product({ name: `${prefix} C Costoso`, category, brand, price: 140 }),
    product({ name: `${prefix} D Otra marca`, category, brand: `Otra marca ${key}`, price: 104 }),
    product({ name: `${prefix} E Otra categoría`, category: `Otra categoría ${key}`, brand, price: 104 }),
  ])
  await promotion(discounted, { discount_percent: 20 })

  await page.goto(`/catalogo?q=${encodeURIComponent(prefix)}`)
  const { filters, headings } = catalog(page)
  await expect(headings).toHaveText([cheap.name, discounted.name, expensive.name, otherBrand.name, otherCategory.name])

  await filters.getByRole('combobox', { name: 'Categoría', exact: true }).selectOption(category)
  await applyFilters(filters)
  await expect(headings).toHaveText([cheap.name, discounted.name, expensive.name, otherBrand.name])

  await filters.getByRole('combobox', { name: 'Marca', exact: true }).selectOption(brand)
  await applyFilters(filters)
  await expect(headings).toHaveText([cheap.name, discounted.name, expensive.name])

  await filters.getByLabel('Precio mínimo', { exact: true }).fill('100')
  await filters.getByLabel('Precio máximo', { exact: true }).fill('110')
  await applyFilters(filters)
  await expect(headings).toHaveText([discounted.name])
})

test('los precios se ordenan en ambos sentidos y solo muestran descuentos vigentes', async ({ page, product, promotion }) => {
  const prefix = `Precios ${crypto.randomUUID()}`
  const [active, expired, future] = await Promise.all([
    product({ name: `${prefix} A Vigente`, price: 120 }),
    product({ name: `${prefix} B Vencida`, price: 80 }),
    product({ name: `${prefix} C Futura`, price: 110 }),
  ])
  await Promise.all([
    promotion(active, { discount_percent: 20 }),
    promotion(expired, { discount_percent: 50, starts_at: dateWithOffset(-7), ends_at: dateWithOffset(-2) }),
    promotion(future, { discount_percent: 60, starts_at: dateWithOffset(2), ends_at: dateWithOffset(7) }),
  ])

  await page.goto(`/catalogo?q=${encodeURIComponent(prefix)}`)
  const { filters, headings, card } = catalog(page)
  const sort = filters.getByRole('combobox', { name: 'Ordenar por', exact: true })
  await sort.selectOption({ label: 'Menor precio' })
  await applyFilters(filters)
  await expect(headings).toHaveText([expired.name, active.name, future.name])

  await expect(card(active).getByText('−20%', { exact: true })).toBeVisible()
  await expect(card(active).getByLabel(`Precio anterior ${formatCatalogPrice(120)}`)).toBeVisible()
  await expect(card(active).getByText(formatCatalogPrice(96), { exact: true })).toBeVisible()
  await expect(card(expired).getByText(formatCatalogPrice(80), { exact: true })).toBeVisible()
  await expect(card(future).getByText(formatCatalogPrice(110), { exact: true })).toBeVisible()
  await expect(card(expired).getByText(/^−\d+%$/)).toHaveCount(0)
  await expect(card(future).getByText(/^−\d+%$/)).toHaveCount(0)

  await sort.selectOption({ label: 'Mayor precio' })
  await applyFilters(filters)
  await expect(headings).toHaveText([future.name, active.name, expired.name])
})
