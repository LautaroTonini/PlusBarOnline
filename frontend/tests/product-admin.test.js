import assert from 'node:assert/strict'
import test from 'node:test'
import { productPayload, promotionPayload, stockPayload } from '../src/api/productAdmin.js'

const fields = {
  name: ' Tónica ', description: ' ', image_url: '', category: ' Bebidas ',
  brand: ' Marca ', price: '12.35', stock: '4', is_alcoholic: 'false', is_active: 'on',
}

test('envía el stock solo en el alta y mantiene el precio decimal como texto', () => {
  const created = productPayload(fields, true)
  const edited = productPayload(fields, false)
  assert.equal(created.stock, 4)
  assert.equal(created.is_active, true)
  assert.equal(created.name, 'Tónica')
  assert.equal(created.description, null)
  assert.equal(edited.price, '12.35')
  assert.equal(edited.is_alcoholic, false)
  assert.equal(Object.hasOwn(edited, 'stock'), false)
  assert.equal(Object.hasOwn(edited, 'is_active'), false)
})

test('distingue un ingreso de una reducción de stock', () => {
  assert.deepEqual(stockPayload({ movement: 'entry', quantity: '4' }), { delta: 4 })
  assert.deepEqual(stockPayload({ movement: 'reduction', quantity: '4' }), { delta: -4 })
})

test('envía la vigencia como UTC y rechaza períodos invertidos', () => {
  assert.deepEqual(promotionPayload({
    discount_percent: '25', starts_at: '2026-12-14T15:00:00-03:00', ends_at: '2026-12-14T19:00:00Z',
  }), {
    discount_percent: 25, starts_at: '2026-12-14T18:00:00.000Z', ends_at: '2026-12-14T19:00:00.000Z',
  })
  assert.throws(() => promotionPayload({
    discount_percent: '10', starts_at: '2026-12-15T10:00', ends_at: '2026-12-14T10:00',
  }), /posterior/)
})
