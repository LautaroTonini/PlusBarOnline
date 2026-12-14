import { useEffect, useState } from 'react'
import { adminProductsPath } from '../api/productAdmin.js'
import { useAuth } from '../auth/context.js'
import Feedback from '../components/Feedback.jsx'
import ProductAdminEditor from '../components/ProductAdminEditor.jsx'
import './ProductAdminPage.css'

const pageSize = 20
const currency = new Intl.NumberFormat('es-AR', { style: 'currency', currency: 'ARS' })

export default function ProductAdminPage() {
  const { authenticatedRequest } = useAuth()
  const [query, setQuery] = useState({ page: 0, version: 0 })
  const [result, setResult] = useState(null)
  const [listingError, setListingError] = useState('')
  const [message, setMessage] = useState('')
  const [editor, setEditor] = useState(null)
  const [statusUpdate, setStatusUpdate] = useState(null)

  useEffect(() => {
    const controller = new AbortController()
    const offset = query.page * pageSize
    authenticatedRequest(`${adminProductsPath}?limit=${pageSize}&offset=${offset}`, { signal: controller.signal })
      .then((data) => {
        if (!controller.signal.aborted) setResult(data)
      })
      .catch((error) => {
        if (!controller.signal.aborted) setListingError(error.message)
      })
    return () => controller.abort()
  }, [authenticatedRequest, query])

  function loadPage(page) {
    setResult(null)
    setListingError('')
    setQuery((previous) => ({ page, version: previous.version + 1 }))
  }

  function openEditor(mode, product = null) {
    setMessage('')
    setEditor({ mode, product })
  }

  function finish(text) {
    setMessage(text)
    setEditor(null)
    loadPage(query.page)
  }

  async function switchStatus(product) {
    setStatusUpdate(product.id)
    setMessage('')
    setListingError('')
    try {
      await authenticatedRequest(`${adminProductsPath}/${product.id}/status`, {
        method: 'PUT', data: { is_active: !product.is_active },
      })
      finish(product.is_active ? 'Producto desactivado.' : 'Producto activado.')
    } catch (error) {
      setListingError(error.message)
    } finally {
      setStatusUpdate(null)
    }
  }

  return <>
    <div className="account-heading">
      <h1>Administración de productos</h1>
      <p className="muted">Gestioná el catálogo, el inventario y las promociones.</p>
    </div>
    <section className="panel" aria-labelledby="products-heading">
      <div className="section-head">
        <h2 id="products-heading">Productos</h2>
        <button className="button primary" type="button" disabled={editor !== null || statusUpdate !== null} onClick={() => openEditor('create')}>Nuevo producto</button>
      </div>
      <Feedback error={listingError} message={message} />
      {editor && <ProductAdminEditor
        key={`${editor.mode}-${editor.product?.id ?? 'new'}`}
        mode={editor.mode}
        product={editor.product}
        onCancel={() => setEditor(null)}
        onSaved={finish}
      />}
      {!result && (listingError
        ? <button className="button secondary" type="button" onClick={() => loadPage(query.page)}>Reintentar</button>
        : <p role="status" className="muted">Cargando productos…</p>)}
      {result?.items.length === 0 && <p className="empty">Todavía no hay productos en este listado.</p>}
      {!!result?.items.length && <ul className="admin-product-list">
        {result.items.map((product) => <li className="admin-product" key={product.id}>
          <div className="admin-product-summary">
            <h3>{product.name}</h3>
            <p className="muted">{product.brand} · {product.category}</p>
          </div>
          <div>
            <p>{currency.format(product.price)} · Stock {product.stock}</p>
            <p className="muted">{product.is_active ? 'Activo' : 'Inactivo'}</p>
          </div>
          <div className="actions">
            <button className="button secondary" type="button" disabled={editor !== null || statusUpdate !== null} onClick={() => openEditor('edit', product)}>Editar</button>
            <button className="button secondary" type="button" disabled={editor !== null || statusUpdate !== null} onClick={() => openEditor('stock', product)}>Ajustar stock</button>
            <button className="button secondary" type="button" disabled={editor !== null || statusUpdate !== null} onClick={() => openEditor('promotion', product)}>Promociones</button>
            <button className={`button ${product.is_active ? 'danger' : 'secondary'}`} type="button" disabled={editor !== null || statusUpdate !== null} onClick={() => switchStatus(product)}>
              {statusUpdate === product.id ? 'Guardando…' : product.is_active ? 'Desactivar' : 'Activar'}
            </button>
          </div>
        </li>)}
      </ul>}
      {!!result && result.total > pageSize && <nav className="actions admin-pagination" aria-label="Páginas de productos">
        <button className="button secondary" type="button" disabled={query.page === 0 || editor !== null || statusUpdate !== null} onClick={() => loadPage(query.page - 1)}>Anterior</button>
        <span>Página {query.page + 1} de {Math.ceil(result.total / pageSize)}</span>
        <button className="button secondary" type="button" disabled={(query.page + 1) * pageSize >= result.total || editor !== null || statusUpdate !== null} onClick={() => loadPage(query.page + 1)}>Siguiente</button>
      </nav>}
    </section>
  </>
}
