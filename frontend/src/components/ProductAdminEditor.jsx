import { useEffect, useState } from 'react'
import { adminProductsPath, productPayload, promotionFormDefaults, promotionPayload, stockPayload } from '../api/productAdmin.js'
import { useAuth } from '../auth/context.js'
import Feedback from './Feedback.jsx'
import FormFields from './FormFields.jsx'

const metadataFields = [
  { name: 'name', label: 'Nombre', maxLength: 150, wide: true },
  { name: 'category', label: 'Categoría', maxLength: 100 },
  { name: 'brand', label: 'Marca', maxLength: 100 },
  { name: 'price', label: 'Precio en pesos argentinos', type: 'number', min: '0', max: '9999999999.99', step: '0.01' },
  { name: 'image_url', label: 'URL o ruta de imagen', maxLength: 2048, required: false, wide: true },
]
const initialStock = { name: 'stock', label: 'Stock inicial', type: 'number', min: '0', max: '2147483647', step: '1' }
const stockFields = [{ name: 'quantity', label: 'Cantidad', type: 'number', min: '1', max: '2147483647', step: '1' }]
const promotionFields = [
  { name: 'discount_percent', label: 'Descuento (%)', type: 'number', min: '1', max: '100', step: '1' },
  { name: 'starts_at', label: 'Inicio (hora local)', type: 'datetime-local', step: '1' },
  { name: 'ends_at', label: 'Fin (hora local)', type: 'datetime-local', step: '1' },
]
const labels = {
  create: { title: 'Nuevo producto', action: 'Crear producto', message: 'Producto registrado.' },
  edit: { title: 'Editar producto', action: 'Guardar cambios', message: 'Producto actualizado.' },
  stock: { title: 'Ajustar stock', action: 'Registrar ajuste', message: 'Stock actualizado.' },
  promotion: { title: 'Nueva promoción', action: 'Crear promoción', message: 'Promoción registrada.' },
  editPromotion: { title: 'Editar promoción', action: 'Guardar promoción', message: 'Promoción actualizada.' },
}
const dateFormat = new Intl.DateTimeFormat('es-AR', { dateStyle: 'short', timeStyle: 'short' })

function Promotions({ productId, onEdit }) {
  const { authenticatedRequest } = useAuth()
  const [promotions, setPromotions] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    authenticatedRequest(`${adminProductsPath}/${productId}/promotions`, { signal: controller.signal })
      .then((data) => {
        if (!controller.signal.aborted) setPromotions(data)
      })
      .catch((failure) => {
        if (!controller.signal.aborted) setError(failure.message)
      })
    return () => controller.abort()
  }, [authenticatedRequest, productId])

  return <section aria-labelledby="product-promotions">
    <h4 id="product-promotions">Últimas promociones</h4>
    <Feedback error={error} />
    {!promotions && !error && <p className="muted" role="status">Cargando promociones…</p>}
    {promotions?.length === 0 && <p className="muted">El producto aún no tiene promociones.</p>}
    {!!promotions?.length && <ul className="admin-promotion-list">
      {promotions.map((promotion) => <li key={promotion.id}>
        <strong>{promotion.discount_percent}%</strong> · {dateFormat.format(new Date(promotion.starts_at))} a {dateFormat.format(new Date(promotion.ends_at))}
        {' '}
        <button type="button" className="button secondary" onClick={() => onEdit(promotion)}>Editar promoción</button>
      </li>)}
    </ul>}
  </section>
}

function MetadataFields({ creating, product }) {
  return <>
    <FormFields fields={creating ? [...metadataFields, initialStock] : metadataFields} defaults={product ?? { stock: 0 }} />
    <div className="field-grid">
      <label className="field">
        Tipo de producto
        <select name="is_alcoholic" required defaultValue={product ? String(product.is_alcoholic) : ''}>
          <option value="">Elegí una opción</option>
          <option value="false">Sin alcohol</option>
          <option value="true">Con alcohol</option>
        </select>
      </label>
      {creating && <label className="admin-check">
        <input type="checkbox" name="is_active" defaultChecked />
        Publicar en el catálogo
      </label>}
      <label className="field field-wide">
        Descripción
        <textarea name="description" rows={3} maxLength={4000} defaultValue={product?.description ?? ''} />
      </label>
    </div>
  </>
}

export default function ProductAdminEditor({ mode, product, onCancel, onSaved }) {
  const { authenticatedRequest } = useAuth()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [promotion, setPromotion] = useState(null)
  const labelsForMode = labels[promotion ? 'editPromotion' : mode]

  async function save(event) {
    event.preventDefault()
    const fields = Object.fromEntries(new FormData(event.currentTarget))
    const productPath = product ? `${adminProductsPath}/${product.id}` : adminProductsPath
    setBusy(true)
    setError('')
    try {
      if (mode === 'stock') {
        await authenticatedRequest(`${productPath}/stock-adjustments`, { method: 'POST', data: stockPayload(fields) })
      } else if (mode === 'promotion') {
        const promotionsPath = `${productPath}/promotions`
        await authenticatedRequest(promotion ? `${promotionsPath}/${promotion.id}` : promotionsPath, {
          method: promotion ? 'PUT' : 'POST', data: promotionPayload(fields),
        })
      } else {
        const method = mode === 'create' ? 'POST' : 'PUT'
        await authenticatedRequest(productPath, { method, data: productPayload(fields, mode === 'create') })
      }
      onSaved(labelsForMode.message)
    } catch (failure) {
      setError(failure.message)
      setBusy(false)
    }
  }

  return <form className="admin-editor" onSubmit={save} aria-labelledby="admin-editor-title" aria-busy={busy}>
    <h3 id="admin-editor-title">{labelsForMode.title}</h3>
    {product && <p className="muted">{product.name}{mode === 'stock' ? ` · Stock actual: ${product.stock}` : ''}</p>}
    <Feedback error={error} />
    <fieldset disabled={busy}>
      {mode === 'stock' && <>
        <label className="field admin-movement">
          Movimiento
          <select name="movement">
            <option value="entry">Ingreso</option>
            <option value="reduction">Reducción</option>
          </select>
        </label>
        <FormFields fields={stockFields} />
      </>}
      {mode === 'promotion' && <>
        <FormFields key={promotion?.id ?? 'new'} fields={promotionFields}
          defaults={promotion ? promotionFormDefaults(promotion) : undefined} />
        {!promotion && <Promotions productId={product.id} onEdit={(item) => { setError(''); setPromotion(item) }} />}
      </>}
      {(mode === 'create' || mode === 'edit') && <MetadataFields creating={mode === 'create'} product={product} />}
      <div className="actions">
        <button className="button primary" type="submit">{busy ? 'Guardando…' : labelsForMode.action}</button>
        <button className="button secondary" type="button" onClick={onCancel}>Cancelar</button>
      </div>
    </fieldset>
  </form>
}
