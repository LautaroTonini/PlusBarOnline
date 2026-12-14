import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { test } from 'node:test'
import { fileURLToPath } from 'node:url'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { formatCatalogPrice } from '../src/api/catalog.js'

const dataDirectory = new URL('../../backend/data/', import.meta.url)

async function readSeed(filename) {
  return JSON.parse(await readFile(new URL(filename, dataDirectory), 'utf8'))
}

test('los placeholders del catálogo existen como imágenes públicas, uno por categoría', async () => {
  const products = await readSeed('products.json')
  const images = new Map(products.map(({ category, image_url }) => [category, image_url]))
  assert.equal(images.size, 10)
  assert.equal(new Set(images.values()).size, 10)
  for (const { category, image_url } of products) {
    assert.equal(image_url, images.get(category))
  }
  for (const image of images.values()) {
    assert.match(image, /^\/catalog-placeholders\/[a-z-]+\.png$/)
    const data = await readFile(new URL(`../public${image}`, import.meta.url))
    assert.equal(data.subarray(0, 8).toString('hex'), '89504e470d0a1a0a')
  }
})

test('las tarjetas muestran imagen y precio de promoción, e indican los productos agotados', async (t) => {
  const [products, promotions] = await Promise.all([readSeed('products.json'), readSeed('promotions.json')])
  const promotion = promotions.find(({ starts_in_days, ends_in_days }) => starts_in_days <= 0 && ends_in_days > 0)
  const promoted = products.find(({ name }) => name === promotion.product_name)
  const soldOut = products.find(({ is_active, stock }) => is_active && stock === 0)
  const root = fileURLToPath(new URL('..', import.meta.url))
  const vite = await createServer({ root, server: { middlewareMode: true, ws: false } })
  t.after(() => vite.close())
  const { default: ProductCard } = await vite.ssrLoadModule('/src/components/ProductCard.jsx')

  const finalPrice = Math.round(Number(promoted.price) * (100 - promotion.discount_percent)) / 100
  const promotedMarkup = renderToStaticMarkup(createElement(ProductCard, {
    product: { ...promoted, available: true, discount_percent: promotion.discount_percent, final_price: finalPrice },
  }))
  assert.ok(promotedMarkup.includes(`src="${promoted.image_url}"`))
  assert.ok(promotedMarkup.includes(promoted.name))
  assert.ok(promotedMarkup.includes(`−${promotion.discount_percent}%`))
  assert.ok(promotedMarkup.includes(`Precio anterior ${formatCatalogPrice(promoted.price)}`))
  assert.ok(promotedMarkup.includes(`<strong>${formatCatalogPrice(finalPrice)}</strong>`))
  assert.ok(promotedMarkup.includes('Disponible'))

  const soldOutMarkup = renderToStaticMarkup(createElement(ProductCard, {
    product: { ...soldOut, available: false, discount_percent: 0, final_price: soldOut.price },
  }))
  assert.ok(soldOutMarkup.includes('Sin stock'))
  assert.doesNotMatch(soldOutMarkup, /catalog-discount|Precio anterior/)
})
