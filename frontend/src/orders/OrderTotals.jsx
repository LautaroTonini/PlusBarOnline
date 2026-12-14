import { money } from './presentation.js'

export default function OrderTotals({ value }) {
  return <dl className="order-totals">
    <div><dt>Subtotal</dt><dd>{money(value.subtotal)}</dd></div>
    <div><dt>Descuentos</dt><dd>{money(value.discount)}</dd></div>
    <div><dt>Total</dt><dd>{money(value.total)}</dd></div>
  </dl>
}
