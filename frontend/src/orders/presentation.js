const currency = new Intl.NumberFormat('es-AR', { style: 'currency', currency: 'ARS' })
const date = new Intl.DateTimeFormat('es-AR', { dateStyle: 'medium', timeStyle: 'short' })

export const orderStatuses = {
  pending: 'Pendiente',
  preparing: 'En preparación',
  ready_for_pickup: 'Listo para retirar',
  shipped: 'En camino',
  completed: 'Entregado',
  cancelled: 'Cancelado',
}

export const paymentMethods = {
  cash: 'Efectivo',
  bank_transfer: 'Transferencia bancaria',
  card: 'Tarjeta',
}

export function money(value) {
  return currency.format(Number(value))
}

export function orderDate(value) {
  return date.format(new Date(/[Zz]|[+-]\d{2}:?\d{2}$/.test(value) ? value : `${value}Z`))
}

export function formatAddress(address) {
  const unit = address.unit ? `, ${address.unit}` : ''
  return `${address.street} ${address.number}${unit}, ${address.postal_code} ${address.city}, ${address.province}, ${address.country}`
}
