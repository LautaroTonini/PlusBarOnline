import { useEffect, useState } from 'react'
import { useAuth } from '../auth/context.js'
import Feedback from '../components/Feedback.jsx'
import { formatAddress, money, orderDate, orderStatuses, paymentMethods } from './presentation.js'
import OrderTotals from './OrderTotals.jsx'
import './orders.css'

const pageSize = 20

export default function OrderCards({ admin = false }) {
  const { authenticatedRequest } = useAuth()
  const endpoint = admin ? '/api/v1/admin/orders' : '/api/v1/orders'
  const [offset, setOffset] = useState(0)
  const [orders, setOrders] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [changing, setChanging] = useState(null)

  useEffect(() => {
    const controller = new AbortController()
    authenticatedRequest(`${endpoint}?offset=${offset}&limit=${pageSize}`, { signal: controller.signal })
      .then((items) => { if (!controller.signal.aborted) setOrders(items) })
      .catch((failure) => { if (!controller.signal.aborted) setError(failure.message) })
    return () => controller.abort()
  }, [authenticatedRequest, endpoint, offset, attempt])

  function reload(nextOffset = offset) {
    setError('')
    setMessage('')
    setOrders(null)
    setOffset(nextOffset)
    setAttempt((previous) => previous + 1)
  }

  async function changeStatus(event, order) {
    event.preventDefault()
    const status = new FormData(event.currentTarget).get('status')
    setError('')
    setMessage('')
    setChanging(order.id)
    try {
      const updated = await authenticatedRequest(`${endpoint}/${order.id}/status`, {
        method: 'PATCH', data: { status },
      })
      setOrders((current) => current.map((item) => item.id === order.id ? updated : item))
      setMessage(`Estado actualizado para el pedido #${order.id}.`)
    } catch (failure) {
      setError(failure.message)
    } finally {
      setChanging(null)
    }
  }

  return <section className="panel" aria-labelledby="orders-title">
    <div className="section-head">
      <div><h1 id="orders-title">{admin ? 'Administrar pedidos' : 'Mis pedidos'}</h1></div>
      {orders && <button type="button" className="button secondary" disabled={changing !== null} onClick={() => reload()}>Actualizar lista</button>}
    </div>
    <Feedback error={error} message={message} />
    {!orders && (error
      ? <button type="button" className="button secondary" onClick={() => reload()}>Reintentar</button>
      : <p role="status">Cargando pedidos…</p>)}
    {orders?.length === 0 && <p className="empty">No hay pedidos en esta página.</p>}
    {!!orders?.length && <ul className="address-list">
      {orders.map((order) => <li key={order.id} className="order-card">
        <div className="section-head">
          <div>
            <h2>Pedido #{order.id}</h2>
            <p className="muted"><time dateTime={order.created_at}>{orderDate(order.created_at)}</time></p>
            {admin && <p className="muted">Cliente #{order.user_id}</p>}
          </div>
          <strong className="order-chip">{orderStatuses[order.status]}</strong>
        </div>
        <p>{order.delivery_address ? `Envío a ${formatAddress(order.delivery_address)}` : 'Retiro en el local'}</p>
        <p>{paymentMethods[order.payment_method]} · Pago pendiente</p>
        <details>
          <summary>Ver productos y total</summary>
          <ul className="order-products">
            {order.items.map((item) => <li key={item.product_id}>
              {item.quantity} × {item.product_name} a {money(item.final_unit_price)}
            </li>)}
          </ul>
          <OrderTotals value={order} />
        </details>
        {!!order.allowed_statuses?.length && <form className="checkout-inline" key={order.status} onSubmit={(event) => changeStatus(event, order)}>
          <label className="field">
            Nuevo estado
            <select name="status" defaultValue="" required disabled={changing !== null}>
              <option value="" disabled>Seleccioná un estado</option>
              {order.allowed_statuses.map((value) => <option key={value} value={value}>{orderStatuses[value]}</option>)}
            </select>
          </label>
          <button type="submit" className="button primary" disabled={changing !== null}>
            {changing === order.id ? 'Guardando…' : 'Cambiar estado'}
          </button>
        </form>}
      </li>)}
    </ul>}
    {orders && (offset !== 0 || orders.length === pageSize) && <nav className="actions order-pages" aria-label="Paginación de pedidos">
      <button type="button" className="button secondary" disabled={offset === 0 || changing !== null} onClick={() => reload(offset - pageSize)}>Anterior</button>
      <span>Página {offset / pageSize + 1}</span>
      <button type="button" className="button secondary" disabled={orders.length < pageSize || changing !== null} onClick={() => reload(offset + pageSize)}>Siguiente</button>
    </nav>}
  </section>
}
