import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router'
import { useAuth } from '../auth/context.js'
import Feedback from '../components/Feedback.jsx'
import { formatAddress, money, paymentMethods } from '../orders/presentation.js'
import OrderTotals from '../orders/OrderTotals.jsx'
import '../orders/orders.css'

const cartEndpoint = '/api/v1/cart'

export default function CartPage() {
  const { authenticatedRequest } = useAuth()
  const [cart, setCart] = useState(null)
  const [addresses, setAddresses] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [addressAttempt, setAddressAttempt] = useState(0)
  const [delivery, setDelivery] = useState('')
  const [error, setError] = useState('')
  const [addressError, setAddressError] = useState('')
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)
  const [uncertain, setUncertain] = useState(false)
  const checkoutAttempt = useRef(null)

  useEffect(() => {
    const controller = new AbortController()
    authenticatedRequest(cartEndpoint, { signal: controller.signal })
      .then((result) => { if (!controller.signal.aborted) setCart(result) })
      .catch((failure) => { if (!controller.signal.aborted) setError(failure.message) })
    return () => controller.abort()
  }, [authenticatedRequest, attempt])

  useEffect(() => {
    if (delivery !== 'shipping') return
    const controller = new AbortController()
    authenticatedRequest('/api/v1/users/me/addresses', { signal: controller.signal })
      .then((result) => { if (!controller.signal.aborted) setAddresses(result) })
      .catch((failure) => { if (!controller.signal.aborted) setAddressError(failure.message) })
    return () => controller.abort()
  }, [authenticatedRequest, delivery, addressAttempt])

  async function editCart(productId, quantity) {
    setError('')
    setMessage('')
    setBusy(true)
    try {
      const options = quantity === undefined ? { method: 'DELETE' } : { method: 'PUT', data: { quantity } }
      const result = await authenticatedRequest(`${cartEndpoint}/items/${productId}`, options)
      setCart(result)
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy(false)
    }
  }

  async function confirmOrder(event) {
    event.preventDefault()
    setError('')
    setMessage('')
    setBusy(true)
    try {
      if (!checkoutAttempt.current) {
        const fields = new FormData(event.currentTarget)
        checkoutAttempt.current = {
          delivery_method: delivery,
          address_id: delivery === 'shipping' ? Number(fields.get('address_id')) : null,
          payment_method: fields.get('payment_method'),
          idempotency_key: crypto.randomUUID(),
        }
      }
      const order = await authenticatedRequest('/api/v1/orders', { method: 'POST', data: checkoutAttempt.current })
      checkoutAttempt.current = null
      setUncertain(false)
      setCart(null)
      setDelivery('')
      setAttempt((previous) => previous + 1)
      setMessage(`Pedido #${order.id} confirmado. El pago queda pendiente.`)
    } catch (failure) {
      const mayHaveCommitted = !!checkoutAttempt.current && (!failure.status || failure.status >= 500)
      setUncertain(mayHaveCommitted)
      if (!mayHaveCommitted) {
        checkoutAttempt.current = null
        setError(failure.message)
        setAttempt((previous) => previous + 1)
      } else {
        setError('No se pudo comprobar el resultado. Reintentá la misma confirmación o consultá Mis pedidos.')
      }
    } finally {
      setBusy(false)
    }
  }

  return <section className="panel" aria-labelledby="cart-title">
    <div className="section-head">
      <div><h1 id="cart-title">Mi carrito</h1></div>
      <Link className="button secondary" to="/pedidos">Mis pedidos</Link>
    </div>
    <Feedback error={error} message={message} />
    {!cart && (error
      ? <button type="button" className="button secondary" onClick={() => { setError(''); setAttempt((previous) => previous + 1) }}>Reintentar</button>
      : <p role="status">Cargando carrito…</p>)}
    {cart?.items.length === 0 && <p className="empty">El carrito está vacío. <Link to="/catalogo">Ir al catálogo</Link></p>}
    {!!cart?.items.length && <div className="checkout-grid">
      <ul className="address-list">
        {cart.items.map((item) => <li className="order-card" key={item.product_id}>
          <h2>{item.product_name}</h2>
          <p>{money(item.final_unit_price)} por unidad{item.discount_percent > 0 && ` · ${item.discount_percent}% de descuento`}</p>
          {!item.available && <p className="feedback error">Revisá las unidades disponibles antes de continuar.</p>}
          <form className="checkout-inline" onSubmit={(event) => {
            event.preventDefault()
            editCart(item.product_id, Number(new FormData(event.currentTarget).get('quantity')))
          }}>
            <label className="field">
              Cantidad
              <input key={item.quantity} type="number" min="1" max={Math.max(1, Math.min(item.stock, 999))}
                name="quantity" required defaultValue={item.quantity} disabled={busy || uncertain} />
            </label>
            <button type="submit" className="button secondary" disabled={busy || uncertain || item.stock < 1}>Guardar</button>
            <button type="button" className="button danger" disabled={busy || uncertain} onClick={() => editCart(item.product_id)}>Quitar</button>
          </form>
        </li>)}
      </ul>
      <div className="order-card">
        <h2>Resumen</h2>
        <OrderTotals value={cart} />
        <form onSubmit={confirmOrder} aria-busy={busy}>
          <fieldset className="checkout-fields" disabled={busy || uncertain}>
            <label className="field">
              Entrega
              <select name="delivery_method" required value={delivery} onChange={(event) => {
                setAddressError('')
                setDelivery(event.target.value)
              }}>
                <option value="" disabled>Elegí una modalidad</option>
                <option value="pickup">Retiro en el local</option>
                <option value="shipping">Envío a domicilio</option>
              </select>
            </label>
            {delivery === 'shipping' && <div>
              {!addresses && !addressError && <p role="status">Cargando direcciones…</p>}
              {addressError && <Feedback error={addressError} />}
              {addressError && <button type="button" className="button secondary" onClick={() => { setAddressError(''); setAddressAttempt((previous) => previous + 1) }}>Reintentar direcciones</button>}
              {addresses?.length === 0 && <p className="muted">Necesitás una dirección de entrega. <Link to="/cuenta/direcciones">Administrar direcciones</Link></p>}
              {!!addresses?.length && <label className="field">
                Dirección
                <select name="address_id" required defaultValue="">
                  <option value="" disabled>Elegí una dirección</option>
                  {addresses.map((address) => <option key={address.id} value={address.id}>{address.label} · {formatAddress(address)}</option>)}
                </select>
              </label>}
            </div>}
            <label className="field">
              Método de pago
              <select name="payment_method" required defaultValue="">
                <option value="" disabled>Elegí un método</option>
                {Object.entries(paymentMethods).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
              </select>
            </label>
          </fieldset>
          <p className="muted checkout-note">Confirmar el pedido registra el método seleccionado y deja el pago pendiente.</p>
          <button type="submit" className="button primary" disabled={busy || (!uncertain && (!cart.can_checkout || (delivery === 'shipping' && !addresses?.length)))}>
            {busy ? 'Procesando…' : uncertain ? 'Reintentar confirmación' : 'Confirmar pedido'}
          </button>
        </form>
      </div>
    </div>}
  </section>
}
