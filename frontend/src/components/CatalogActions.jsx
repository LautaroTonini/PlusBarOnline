import { useState } from 'react'
import { Link } from 'react-router'
import { useAuth } from '../auth/context.js'

export default function CatalogActions({ product, onNavigate }) {
  const { user, authenticatedRequest } = useAuth()
  const [busy, setBusy] = useState(false)
  const [result, setResult] = useState(null)

  if (!product.available) return null
  if (!user) return <Link to="/ingresar" className="button secondary" onClick={onNavigate}>Ingresar para comprar</Link>

  async function addProduct() {
    setBusy(true)
    setResult(null)
    try {
      await authenticatedRequest('/api/v1/cart/items', {
        method: 'POST', data: { product_id: product.id, quantity: 1 },
      })
      setResult({ message: 'Producto agregado al carrito.' })
    } catch (error) {
      setResult({ error: error.message })
    } finally {
      setBusy(false)
    }
  }

  return <div className="catalog-action">
    <button className="button primary" type="button" onClick={addProduct} disabled={busy}>
      {busy ? 'Agregando…' : 'Agregar al carrito'}
    </button>
    {result?.error && <p className="feedback error" role="alert">{result.error}</p>}
    {result?.message && <p className="feedback success" role="status">{result.message} <Link to="/carrito" onClick={onNavigate}>Ver carrito</Link></p>}
  </div>
}
