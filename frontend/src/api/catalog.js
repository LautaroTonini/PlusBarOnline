import { request } from './client.js'

const pageSize = 24
const prices = new Intl.NumberFormat('es-AR', { style: 'currency', currency: 'ARS' })

export function buildCatalogQuery(filters, offset = 0) {
  const query = new URLSearchParams({ limit: pageSize, offset })
  for (const field of ['q', 'category', 'brand', 'min_price', 'max_price', 'sort']) {
    const value = filters[field]?.trim()
    if (value) query.set(field, value)
  }
  return query
}

export function getCatalog(filters, offset, signal) {
  return request(`/api/v1/products?${buildCatalogQuery(filters, offset)}`, { signal })
}

export function getCatalogFilters(signal) {
  return request('/api/v1/products/filters', { signal })
}

export function formatCatalogPrice(price) {
  return prices.format(price)
}
