export const adminProductsPath = '/api/v1/admin/products'

export function productPayload(fields, creating) {
  const product = {
    name: fields.name.trim(),
    description: fields.description.trim() || null,
    image_url: fields.image_url.trim() || null,
    category: fields.category.trim(),
    brand: fields.brand.trim(),
    price: fields.price,
    is_alcoholic: fields.is_alcoholic === 'true',
  }

  if (creating) {
    product.stock = Number(fields.stock)
    product.is_active = fields.is_active === 'on'
  }
  return product
}

export function stockPayload(fields) {
  const quantity = Number(fields.quantity)
  return { delta: fields.movement === 'reduction' ? -quantity : quantity }
}

function localDateTime(value) {
  const date = new Date(value)
  return new Date(date.getTime() - date.getTimezoneOffset() * 60_000).toISOString().slice(0, 19)
}

export function promotionFormDefaults(promotion) {
  return {
    discount_percent: promotion.discount_percent,
    starts_at: localDateTime(promotion.starts_at),
    ends_at: localDateTime(promotion.ends_at),
  }
}

export function promotionPayload(fields) {
  const startsAt = new Date(fields.starts_at)
  const endsAt = new Date(fields.ends_at)
  if (!Number.isFinite(startsAt.valueOf()) || !Number.isFinite(endsAt.valueOf()) || endsAt <= startsAt) {
    throw new Error('El fin de la promoción debe ser posterior al inicio.')
  }
  return {
    discount_percent: Number(fields.discount_percent),
    starts_at: startsAt.toISOString(),
    ends_at: endsAt.toISOString(),
  }
}
