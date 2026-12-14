import assert from 'node:assert/strict'
import { test } from 'node:test'
import { buildCatalogQuery, formatCatalogPrice } from '../src/api/catalog.js'

test('catalog query serializes trim, ranges, sort and pagination', () => {
  const query = buildCatalogQuery({
    q: ' 100% naranja ', category: 'Sin alcohol', brand: '', min_price: '0', max_price: '13.50',
    sort: 'price_desc', ignored: 'never sent',
  }, 24)
  assert.equal(query.toString(), 'limit=24&offset=24&q=100%25+naranja&category=Sin+alcohol&min_price=0&max_price=13.50&sort=price_desc')
})

test('catalog price formats as ARS and keeps two decimal places', () => {
  assert.match(formatCatalogPrice('50.25'), /\$\s*50,25/)
})
