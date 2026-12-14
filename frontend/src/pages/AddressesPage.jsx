import { useEffect, useState } from 'react'
import { useAuth } from '../auth/context.js'
import Feedback from '../components/Feedback.jsx'
import FormFields from '../components/FormFields.jsx'

const path = '/api/v1/users/me/addresses'
const fields = [
  { name: 'label', label: 'Nombre de la dirección', maxLength: 60, placeholder: 'Casa', wide: true },
  { name: 'street', label: 'Calle', maxLength: 120, autoComplete: 'address-line1' },
  { name: 'number', label: 'Número', maxLength: 20 },
  { name: 'unit', label: 'Piso o departamento (opcional)', required: false, maxLength: 50, autoComplete: 'address-line2' },
  { name: 'city', label: 'Localidad', maxLength: 100, autoComplete: 'address-level2' },
  { name: 'province', label: 'Provincia', maxLength: 100, autoComplete: 'address-level1' },
  { name: 'postal_code', label: 'Código postal', maxLength: 20, autoComplete: 'postal-code' },
  { name: 'country', label: 'País', maxLength: 80, autoComplete: 'country-name' },
]

export default function AddressesPage() {
  const { authenticatedRequest } = useAuth()
  const [addresses, setAddresses] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [editor, setEditor] = useState(null)
  const [removal, setRemoval] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    authenticatedRequest(path, { signal: controller.signal })
      .then((result) => { if (!controller.signal.aborted) setAddresses(result) })
      .catch((failure) => { if (!controller.signal.aborted) setError(failure.message) })
    return () => controller.abort()
  }, [authenticatedRequest, attempt])

  function openEditor(address) {
    setRemoval(null)
    setError('')
    setMessage('')
    setEditor(address)
  }

  async function save(event) {
    event.preventDefault()
    const data = Object.fromEntries(new FormData(event.currentTarget))
    data.unit = data.unit.trim() || null
    setError('')
    setBusy(true)
    try {
      const id = editor.id
      const saved = await authenticatedRequest(id ? `${path}/${id}` : path, { method: id ? 'PUT' : 'POST', data })
      setAddresses((current) => id ? current.map((address) => address.id === id ? saved : address) : [...current, saved])
      setEditor(null)
      setMessage(id ? 'Dirección actualizada.' : 'Dirección agregada.')
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy(false)
    }
  }

  async function remove(id) {
    setError('')
    setBusy(true)
    try {
      await authenticatedRequest(`${path}/${id}`, { method: 'DELETE' })
      setAddresses((current) => current.filter((address) => address.id !== id))
      setRemoval(null)
      setMessage('Dirección eliminada.')
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy(false)
    }
  }

  return <section className="panel" aria-labelledby="address-title">
    <div className="section-head">
      <div><h2 id="address-title">Mis direcciones</h2><p className="muted">Consultá y administrá tus domicilios guardados.</p></div>
      {addresses && <button className="button primary" type="button" onClick={() => openEditor({ country: 'Argentina' })} disabled={busy || !!editor}>Agregar dirección</button>}
    </div>
    <Feedback error={error} message={message} />
    {!addresses && (error
      ? <button className="button secondary" type="button" onClick={() => { setError(''); setAttempt(attempt + 1) }}>Reintentar</button>
      : <p className="muted" role="status">Cargando direcciones…</p>)}
    {editor && <form className="address-editor" onSubmit={save} aria-busy={busy}>
      <h3>{editor.id ? 'Editar dirección' : 'Nueva dirección'}</h3>
      <FormFields key={editor.id ?? 'new'} fields={fields} defaults={editor} disabled={busy} />
      <div className="actions">
        <button className="button primary" type="submit" disabled={busy}>{busy ? 'Guardando…' : 'Guardar dirección'}</button>
        <button className="button secondary" type="button" onClick={() => { setEditor(null); setError('') }} disabled={busy}>Cancelar</button>
      </div>
    </form>}
    {addresses?.length === 0 && !editor && <p className="empty">Todavía no guardaste ninguna dirección.</p>}
    {!!addresses?.length && <ul className="address-list">
      {addresses.map((address) => <li key={address.id} className="address-card">
        <div>
          <h3>{address.label}</h3>
          <p>{address.street} {address.number}{address.unit ? `, ${address.unit}` : ''}</p>
          <p className="muted">{address.postal_code} {address.city}, {address.province}, {address.country}</p>
        </div>
        {removal === address.id ? <div className="address-confirm">
          <p>¿Eliminar «{address.label}» de tus direcciones?</p>
          <div className="actions">
            <button className="button danger" type="button" disabled={busy} onClick={() => remove(address.id)}>{busy ? 'Eliminando…' : 'Confirmar eliminación'}</button>
            <button className="button secondary" type="button" disabled={busy} onClick={() => { setRemoval(null); setError('') }}>Cancelar</button>
          </div>
        </div> : <div className="actions">
          <button className="button secondary" type="button" disabled={busy || !!editor} onClick={() => openEditor(address)}>Editar</button>
          <button className="button danger" type="button" disabled={busy || !!editor} onClick={() => { setRemoval(address.id); setError(''); setMessage('') }}>Eliminar</button>
        </div>}
      </li>)}
    </ul>}
  </section>
}
