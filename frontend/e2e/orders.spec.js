import { money } from '../src/orders/presentation.js'
import { expect, headers, test } from './fixtures.js'

const cartPath = '/api/v1/cart'
const ordersPath = '/api/v1/orders'
const adminProductsPath = '/api/v1/admin/products'
const adminOrdersPath = '/api/v1/admin/orders'

function mainNavigation(page) {
  return page.getByRole('navigation', { name: 'Navegación principal' })
}

function productCard(page, name) {
  return page.getByRole('article').filter({
    has: page.getByRole('heading', { name, exact: true }),
  })
}

function orderCard(page, orderId) {
  return page.getByRole('listitem').filter({
    has: page.getByRole('heading', { name: `Pedido #${orderId}`, exact: true }),
  })
}

async function addFromCatalog(page, product) {
  const navigation = mainNavigation(page)
  await navigation.getByRole('link', { name: 'Catálogo', exact: true }).click()
  const filters = page.getByRole('form', { name: 'Filtros del catálogo' })
  await filters.getByRole('searchbox', { name: 'Buscar por nombre' }).fill(product.name)
  await filters.getByRole('button', { name: 'Aplicar filtros' }).click()
  const card = productCard(page, product.name)
  await card.getByRole('button', { name: 'Agregar al carrito' }).click()
  await expect(card.getByRole('status')).toContainText('Producto agregado al carrito.')
}

async function addThroughApi(api, customer, item, quantity = 1) {
  const response = await api.post(`${cartPath}/items`, {
    headers: headers(customer),
    data: { product_id: item.id, quantity },
  })
  await expect(response).toBeOK()
  return response.json()
}

function cartItem(page, item) {
  return page.getByRole('listitem').filter({
    has: page.getByRole('heading', { name: item.name, exact: true }),
  })
}

async function expectAmounts(summary, { subtotal, discount, total }) {
  for (const [label, value] of Object.entries({ Subtotal: subtotal, Descuentos: discount, Total: total })) {
    const row = summary.getByText(label, { exact: true }).locator('..')
    await expect(row.getByText(money(value), { exact: true })).toBeVisible()
  }
}

async function readStock(api, customer, item) {
  const response = await api.get(cartPath, { headers: headers(customer) })
  await expect(response).toBeOK()
  const { items } = await response.json()
  return items.find((line) => line.product_id === item.id)?.stock
}

async function checkoutByForm(page, { delivery, payment, addressId }) {
  await page.getByRole('combobox', { name: 'Entrega', exact: true }).selectOption(delivery)
  if (addressId !== undefined) {
    await page.getByRole('combobox', { name: 'Dirección', exact: true }).selectOption(String(addressId))
  }
  await page.getByRole('combobox', { name: 'Método de pago', exact: true }).selectOption(payment)
}

function waitForCheckout(page) {
  return page.waitForResponse((response) => new URL(response.url()).pathname === ordersPath
    && response.request().method() === 'POST')
}

test.describe('HU04 — Pedidos', () => {
  test('agrega desde el catálogo, modifica cantidades y quita productos del carrito', async ({
    page, account, loginAs, product, promotion,
  }) => {
    const customer = await account()
    const [discounted, removable] = await Promise.all([
      product({ price: '10.05', stock: 5 }),
      product({ price: '12.00', stock: 2 }),
    ])
    await promotion(discounted, { discount_percent: 10 })

    await loginAs(customer)
    await addFromCatalog(page, discounted)
    await addFromCatalog(page, removable)
    await mainNavigation(page).getByRole('link', { name: 'Carrito', exact: true }).click()

    const summary = page.locator('.order-totals')
    await expectAmounts(summary, { subtotal: 22.05, discount: 1, total: 21.05 })
    const quantity = cartItem(page, discounted).getByLabel('Cantidad')
    await expect(quantity).toHaveValue('1')
    await quantity.fill('3')
    await cartItem(page, discounted).getByRole('button', { name: 'Guardar' }).click()
    await expectAmounts(summary, { subtotal: 42.15, discount: 3, total: 39.15 })
    await expect(quantity).toHaveValue('3')

    await cartItem(page, removable).getByRole('button', { name: 'Quitar' }).click()
    await expect(cartItem(page, removable)).toHaveCount(0)
    await expectAmounts(summary, { subtotal: 30.15, discount: 3, total: 27.15 })
    await cartItem(page, discounted).getByRole('button', { name: 'Quitar' }).click()
    await expect(page.getByText('El carrito está vacío.')).toBeVisible()
  })

  test('confirma un envío con dirección propia, transferencia pendiente e historial privado', async ({
    api, page, account, address, product, promotion, loginAs,
  }) => {
    const [customer, stranger, item] = await Promise.all([
      account(), account(), product({ price: '125.00', stock: 4 }),
    ])
    const [deliveryAddress] = await Promise.all([
      address(customer, { label: 'Casa de entrega', street: 'Avenida de Prueba' }),
      address(stranger, { label: 'Dirección ajena' }),
      promotion(item, { discount_percent: 20 }),
    ])
    await Promise.all([addThroughApi(api, customer, item, 2), addThroughApi(api, stranger, item)])
    await loginAs(customer)
    await mainNavigation(page).getByRole('link', { name: 'Carrito', exact: true }).click()

    await checkoutByForm(page, {
      delivery: 'shipping', addressId: deliveryAddress.id, payment: 'bank_transfer',
    })
    await expect(page.getByRole('combobox', { name: 'Dirección', exact: true })
      .getByRole('option', { name: /Dirección ajena/ })).toHaveCount(0)
    await expectAmounts(page.locator('.order-totals'), { subtotal: 250, discount: 50, total: 200 })
    const [confirmation] = await Promise.all([
      waitForCheckout(page),
      page.getByRole('button', { name: 'Confirmar pedido' }).click(),
    ])
    expect(confirmation.status()).toBe(201)
    const order = await confirmation.json()
    expect(order).toMatchObject({
      payment_method: 'bank_transfer',
      payment_status: 'pending',
      delivery_method: 'shipping',
      delivery_address: { street: deliveryAddress.street, number: deliveryAddress.number },
      items: [{ product_id: item.id, quantity: 2, final_unit_price: '100.00' }],
    })
    await expect(page.getByText(`Pedido #${order.id} confirmado. El pago queda pendiente.`)).toBeVisible()
    await expect(page.getByText('El carrito está vacío.')).toBeVisible()
    expect(await readStock(api, stranger, item)).toBe(2)

    await mainNavigation(page).getByRole('link', { name: 'Mis pedidos' }).click()
    const ownOrder = orderCard(page, order.id)
    await expect(ownOrder.getByText(/^Envío a Avenida de Prueba/)).toBeVisible()
    await expect(ownOrder.getByText('Transferencia bancaria · Pago pendiente')).toBeVisible()
    await ownOrder.getByText('Ver productos y total').click()
    await expectAmounts(ownOrder.locator('.order-totals'), { subtotal: 250, discount: 50, total: 200 })

    const ownerResponse = await api.get(`${ordersPath}/${order.id}`, { headers: headers(customer) })
    await expect(ownerResponse).toBeOK()
    const forbiddenOrder = await api.get(`${ordersPath}/${order.id}`, { headers: headers(stranger) })
    expect(forbiddenOrder.status()).toBe(404)
    const forbiddenAdmin = await api.get(`${adminOrdersPath}/${order.id}`, { headers: headers(customer) })
    expect(forbiddenAdmin.status()).toBe(403)
    await mainNavigation(page).getByRole('button', { name: 'Cerrar sesión' }).click()
    await loginAs(stranger)
    await mainNavigation(page).getByRole('link', { name: 'Mis pedidos' }).click()
    await expect(page.getByText('No hay pedidos en esta página.')).toBeVisible()
    await expect(orderCard(page, order.id)).toHaveCount(0)
  })

  test('reintenta el retiro al perder la respuesta y permite avanzar estados desde administración', async ({
    api, page, account, admin, product, loginAs,
  }) => {
    const [customer, observer, item] = await Promise.all([
      account(), account(), product({ price: '50.00', stock: 3 }),
    ])
    await Promise.all([addThroughApi(api, customer, item, 2), addThroughApi(api, observer, item)])
    await loginAs(customer)
    await mainNavigation(page).getByRole('link', { name: 'Carrito', exact: true }).click()
    await checkoutByForm(page, { delivery: 'pickup', payment: 'card' })
    await expect(page.getByRole('combobox', { name: 'Dirección', exact: true })).toHaveCount(0)

    const submitted = []
    let firstOrder
    await page.route('**/api/v1/orders', async (route) => {
      if (route.request().method() !== 'POST') {
        await route.continue()
        return
      }
      submitted.push(route.request().postDataJSON())
      if (submitted.length === 1) {
        const response = await route.fetch()
        expect(response.status()).toBe(201)
        firstOrder = await response.json()
        await route.abort('failed')
        return
      }
      await route.continue()
    })
    await page.getByRole('button', { name: 'Confirmar pedido' }).click()
    await expect(page.getByRole('alert')).toContainText('No se pudo comprobar el resultado.')
    expect(firstOrder).toMatchObject({
      delivery_method: 'pickup', delivery_address: null, payment_method: 'card', payment_status: 'pending',
    })
    expect(await readStock(api, observer, item)).toBe(1)

    const [retry] = await Promise.all([
      waitForCheckout(page),
      page.getByRole('button', { name: 'Reintentar confirmación' }).click(),
    ])
    expect(retry.status()).toBe(201)
    expect(await retry.json()).toEqual(firstOrder)
    expect(submitted).toHaveLength(2)
    expect(submitted[1]).toEqual(submitted[0])
    await expect(page.getByText(`Pedido #${firstOrder.id} confirmado. El pago queda pendiente.`)).toBeVisible()
    expect(await readStock(api, observer, item)).toBe(1)
    const history = await api.get(ordersPath, { headers: headers(customer) })
    await expect(history).toBeOK()
    expect(await history.json()).toEqual([firstOrder])

    await mainNavigation(page).getByRole('button', { name: 'Cerrar sesión' }).click()
    await loginAs(admin)
    await mainNavigation(page).getByRole('link', { name: 'Administración' }).click()
    await page.getByRole('navigation', { name: 'Secciones de administración' })
      .getByRole('link', { name: 'Pedidos', exact: true }).click()
    await expect(page.getByRole('heading', { name: 'Administrar pedidos' })).toBeVisible()
    const managed = orderCard(page, firstOrder.id)
    await expect(managed.getByText('Retiro en el local')).toBeVisible()
    for (const [state, label] of [
      ['preparing', 'En preparación'], ['ready_for_pickup', 'Listo para retirar'], ['completed', 'Entregado'],
    ]) {
      await managed.getByRole('combobox', { name: 'Nuevo estado', exact: true }).selectOption(state)
      await managed.getByRole('button', { name: 'Cambiar estado' }).click()
      await expect(managed.locator('.order-chip')).toHaveText(label)
    }
    await expect(managed.getByText('Tarjeta · Pago pendiente')).toBeVisible()
    await expect(managed.getByRole('button', { name: 'Cambiar estado' })).toHaveCount(0)

    const customerOrder = await api.get(`${ordersPath}/${firstOrder.id}`, { headers: headers(customer) })
    await expect(customerOrder).toBeOK()
    expect(await customerOrder.json()).toMatchObject({ status: 'completed', payment_status: 'pending' })
  })

  test('rechaza el pedido si cambia la disponibilidad después de cargar el carrito', async ({
    api, page, account, admin, product, loginAs,
  }) => {
    const [customer, item] = await Promise.all([account(), product({ price: '75.00', stock: 2 })])
    await addThroughApi(api, customer, item, 2)
    await loginAs(customer)
    await mainNavigation(page).getByRole('link', { name: 'Carrito', exact: true }).click()
    await checkoutByForm(page, { delivery: 'pickup', payment: 'cash' })
    const confirm = page.getByRole('button', { name: 'Confirmar pedido' })
    await expect(confirm).toBeEnabled()

    const adjustment = await api.post(`${adminProductsPath}/${item.id}/stock-adjustments`, {
      headers: headers(admin), data: { delta: -1 },
    })
    await expect(adjustment).toBeOK()
    const [rejected] = await Promise.all([waitForCheckout(page), confirm.click()])
    expect(rejected.status()).toBe(409)
    await expect(page.getByRole('alert')).toBeVisible()
    await expect(cartItem(page, item).getByText('Revisá las unidades disponibles antes de continuar.')).toBeVisible()
    await expect(confirm).toBeDisabled()
    expect(await readStock(api, customer, item)).toBe(1)
    const history = await api.get(ordersPath, { headers: headers(customer) })
    await expect(history).toBeOK()
    expect(await history.json()).toEqual([])
  })
})
