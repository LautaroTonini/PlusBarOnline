import { formatCatalogPrice } from '../src/api/catalog.js'
import { test, expect } from './fixtures.js'

const chatEndpoint = '/api/v1/chat/messages'
const imageUrl = '/catalog-placeholders/sin-alcohol.png'

function plusTender(page) {
  return page.getByRole('region', { name: 'PlusTender' })
}

async function openChat(page) {
  await page.getByRole('button', { name: 'PlusTender', exact: true }).click()
  const chat = plusTender(page)
  await expect(chat.getByRole('textbox', { name: 'Tu consulta' })).toBeFocused()
  return chat
}

function isChatResponse(response) {
  return response.request().method() === 'POST' && new URL(response.url()).pathname === chatEndpoint
}

async function ask(page, chat, message, button = 'Enviar') {
  await chat.getByRole('textbox', { name: 'Tu consulta' }).fill(message)
  const [response] = await Promise.all([
    page.waitForResponse(isChatResponse),
    chat.getByRole('button', { name: button, exact: true }).click(),
  ])
  return response
}

function testProductName() {
  return `Nube${crypto.randomUUID().replaceAll('-', '')}`
}

test('abre y cierra PlusTender y conserva la receta de cóctel en la sesión', async ({
  page, configureChat, account, loginAs,
}) => {
  await configureChat()
  await loginAs(await account())
  const chat = await openChat(page)
  const response = await ask(page, chat, 'Receta de gin tonic')
  expect(response.status()).toBe(200)
  expect((await response.json()).provider_unavailable).toBe(false)

  const recipe = chat.getByRole('article').filter({ has: page.getByRole('heading', { name: 'Gin tonic', exact: true }) })
  await expect(recipe.getByText('45 ml de gin', { exact: true })).toBeVisible()
  await expect(recipe.getByText(/Llená un vaso con hielo/)).toBeVisible()

  await chat.getByRole('button', { name: 'Cerrar asistente' }).click()
  await expect(chat).toHaveCount(0)
  await expect(page.getByRole('button', { name: 'PlusTender', exact: true })).toHaveAttribute('aria-expanded', 'false')
  await openChat(page)
  await expect(recipe).toBeVisible()
  await chat.getByRole('textbox', { name: 'Tu consulta' }).press('Escape')
  await expect(chat).toHaveCount(0)
})

test('recomienda productos de MySQL, muestra la promoción y usa el contexto de la conversación', async ({
  page, configureChat, account, loginAs, product, promotion,
}) => {
  await configureChat()
  const item = await product({ name: testProductName(), price: 250, stock: 4, image_url: imageUrl, is_alcoholic: false })
  await promotion(item, { discount_percent: 20 })
  await loginAs(await account())
  const chat = await openChat(page)

  const question = `Precio de ${item.name}`
  const response = await ask(page, chat, question)
  expect(response.status()).toBe(200)
  const result = await response.json()
  expect(result.provider_unavailable).toBe(false)
  expect(result.products.map(({ id }) => id)).toEqual([item.id])

  const heading = chat.getByRole('heading', { name: item.name, exact: true })
  const card = chat.getByRole('listitem').filter({ has: page.getByRole('heading', { name: item.name, exact: true }) })
  await expect(card.getByText(formatCatalogPrice(200), { exact: true })).toBeVisible()
  await expect(card.getByText('20% de descuento')).toBeVisible()
  const image = card.locator('img')
  await expect(image).toHaveAttribute('src', imageUrl)
  await image.scrollIntoViewIfNeeded()
  await expect.poll(() => image.evaluate((element) => element.naturalWidth)).toBeGreaterThan(0)

  const followUp = '¿Cuánto cuesta esa?'
  const next = await ask(page, chat, followUp)
  expect(next.status()).toBe(200)
  expect(next.request().postDataJSON()).toEqual({ message: followUp, recent_questions: [question] })
  expect((await next.json()).products.map(({ id }) => id)).toEqual([item.id])
  await expect(heading).toHaveCount(2)
  await card.last().getByRole('link', { name: 'Ver en el catálogo' }).click()
  await expect(page).toHaveURL((url) => url.pathname === '/catalogo' && url.searchParams.get('q') === item.name)
  await expect(page.getByRole('region', { name: 'Productos' }).getByRole('heading', { name: item.name })).toBeVisible()
})

test('recomienda una receta sin alcohol aunque la sesión sea adulta', async ({
  page, configureChat, account, loginAs,
}) => {
  await configureChat()
  await loginAs(await account())
  const chat = await openChat(page)
  const response = await ask(page, chat, 'Receta de mojito sin alcohol')
  expect(response.status()).toBe(200)
  const result = await response.json()
  expect(result.provider_unavailable).toBe(false)
  expect(result.recipes).toHaveLength(1)
  expect([...result.recipes, ...result.products].every((entry) => !entry.is_alcoholic)).toBe(true)

  await expect(chat.getByRole('heading', { name: 'Mojito sin alcohol', exact: true })).toBeVisible()
  await expect(chat.getByText('Menta fresca', { exact: true })).toBeVisible()
  await expect(chat.getByRole('heading', { name: 'Mojito', exact: true })).toHaveCount(0)
  await expect(chat.getByText(/Las sugerencias se limitan a opciones sin alcohol/)).toBeVisible()
})

test('muestra el catálogo verificado como fallback cuando Gemini falla', async ({
  page, configureChat, account, loginAs, product,
}) => {
  await configureChat({ mode: 'unavailable' })
  const item = await product({ name: testProductName(), price: 125, stock: 2, is_alcoholic: false })
  await loginAs(await account())
  const chat = await openChat(page)
  const response = await ask(page, chat, `Precio de ${item.name}`)
  expect(response.status()).toBe(200)
  const result = await response.json()
  expect(result.provider_unavailable).toBe(true)
  expect(result.products.map(({ id }) => id)).toEqual([item.id])
  await expect(chat.getByRole('heading', { name: item.name, exact: true })).toBeVisible()
  await expect(chat.getByText(formatCatalogPrice(125), { exact: true })).toBeVisible()
  await expect(chat.getByText(/Te mostramos las opciones verificadas/)).toBeVisible()
})

test('respeta Retry-After al superar el límite real de solicitudes', async ({ page, configureChat }) => {
  await configureChat()
  await page.clock.install()
  await page.goto('/')
  const chat = await openChat(page)
  for (let attempt = 1; attempt <= 5; attempt++) {
    const response = await ask(page, chat, `Hola ${attempt}`)
    expect(response.status()).toBe(200)
  }

  const blockedQuestion = '¿Podés darme una receta?'
  const limited = await ask(page, chat, blockedQuestion)
  expect(limited.status()).toBe(429)
  const retryAfter = Number(await limited.headerValue('retry-after'))
  expect(retryAfter).toBeGreaterThan(0)
  await expect(chat.getByRole('alert')).toHaveText('Probá de nuevo en unos segundos.')
  await expect(chat.getByRole('textbox', { name: 'Tu consulta' })).toHaveValue(blockedQuestion)

  const retry = chat.getByRole('button', { name: 'Reintentar', exact: true })
  await expect(retry).toBeDisabled()
  await page.clock.fastForward((retryAfter + 1) * 1000)
  await expect(retry).toBeEnabled()
})

test('conserva el mensaje ante un error de conexión y permite reintentar', async ({
  page, configureChat,
}) => {
  await configureChat()
  const matchesChat = (url) => url.pathname === chatEndpoint
  const disconnect = (route) => route.abort('failed')
  await page.route(matchesChat, disconnect)
  await page.goto('/')
  const chat = await openChat(page)
  const question = 'Receta de limonada'
  const input = chat.getByRole('textbox', { name: 'Tu consulta' })
  await input.fill(question)
  await chat.getByRole('button', { name: 'Enviar', exact: true }).click()
  await expect(chat.getByRole('alert')).toContainText('No se pudo conectar con PlusBar')
  await expect(input).toHaveValue(question)

  await page.unroute(matchesChat, disconnect)
  const response = await ask(page, chat, question, 'Reintentar')
  expect(response.status()).toBe(200)
  await expect(chat.getByRole('heading', { name: 'Limonada con menta', exact: true })).toBeVisible()
  await expect(chat.getByRole('alert')).toHaveCount(0)
})
