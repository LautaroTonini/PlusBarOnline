import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router'
import { formatCatalogPrice } from '../api/catalog.js'
import { request } from '../api/client.js'
import { useAuth } from '../auth/context.js'
import CatalogActions from './CatalogActions.jsx'
import ProductImage from './ProductImage.jsx'
import './ChatAssistant.css'

const endpoint = '/api/v1/chat/messages'
const maxTurns = 20
const maxRecentQuestions = 4
const requestTimeout = 20000
const defaultRetryDelay = 60000

function retryDelay(retryAfter) {
  if (!retryAfter) return defaultRetryDelay
  const seconds = Number(retryAfter)
  const delay = Number.isFinite(seconds) ? seconds * 1000 : Date.parse(retryAfter) - Date.now()
  return Number.isFinite(delay) ? Math.min(2147483647, Math.max(1000, delay)) : defaultRetryDelay
}

function Reply({ response, onNavigate }) {
  return <div className="chat-reply">
    <p className="chat-answer">{response.answer}</p>
    {response.recipes.map((recipe) => <article className="chat-card" key={recipe.id}>
      <h3>{recipe.name}</h3>
      <ul>
        {recipe.ingredients.map((ingredient) => <li key={ingredient}>{ingredient}</li>)}
      </ul>
      <p>{recipe.instructions}</p>
    </article>)}
    {response.products.length > 0 && <ul className="chat-products">
      {response.products.map((product) => <li className="chat-card" key={product.id}>
        <div className="chat-product">
          <div className="chat-product-image">
            <ProductImage key={product.image_url} src={product.image_url} emptyClassName="chat-product-image-empty" />
          </div>
          <div>
            <h3>{product.name}</h3>
            <p>{product.brand} · {product.category}</p>
            {product.description && <p className="chat-product-description">{product.description}</p>}
            <p>
              <strong>{formatCatalogPrice(product.price)}</strong>
              {product.discount_percent > 0 && <span> · {product.discount_percent}% de descuento</span>}
            </p>
          </div>
        </div>
        <div className="chat-product-actions">
          <Link to={{ pathname: '/catalogo', search: new URLSearchParams({ q: product.name }).toString() }}
            onClick={onNavigate}>Ver en el catálogo</Link>
          <CatalogActions product={{ id: product.id, available: true }} onNavigate={onNavigate} />
        </div>
      </li>)}
    </ul>}
    {response.provider_unavailable &&
      <p className="muted">El servicio de IA no está disponible. Te mostramos las opciones verificadas.</p>}
  </div>
}

function ChatPanel({ send }) {
  const [open, setOpen] = useState(false)
  const [message, setMessage] = useState('')
  const [turns, setTurns] = useState([])
  const [pending, setPending] = useState('')
  const [error, setError] = useState(null)
  const [retryAt, setRetryAt] = useState(0)
  const launcher = useRef(null)
  const input = useRef(null)
  const conversation = useRef(null)
  const controller = useRef(null)
  const nextId = useRef(0)

  const content = message.trim()
  const sameFailedQuestion = error?.question === content
  const canSend = !pending && !retryAt && content.length >= 2 && (!sameFailedQuestion || error.retryable)

  useEffect(() => () => {
    controller.current?.abort()
    controller.current = null
  }, [])
  useEffect(() => {
    if (open) input.current?.focus()
  }, [open])
  useEffect(() => {
    if (open && conversation.current) conversation.current.scrollTop = conversation.current.scrollHeight
  }, [open, turns, pending, error])
  useEffect(() => {
    if (!retryAt) return
    const timer = window.setTimeout(() => setRetryAt(0), Math.max(0, retryAt - Date.now()))
    return () => window.clearTimeout(timer)
  }, [retryAt])

  function close() {
    setOpen(false)
    launcher.current?.focus()
  }

  function clear() {
    controller.current?.abort()
    controller.current = null
    setTurns([])
    setPending('')
    setError(null)
    setMessage('')
    input.current?.focus()
  }

  async function submit(event) {
    event.preventDefault()
    if (!canSend || controller.current) return
    const execution = new AbortController()
    let timedOut = false
    const timeout = window.setTimeout(() => {
      timedOut = true
      execution.abort()
    }, requestTimeout)
    controller.current = execution
    setError(null)
    setPending(content)
    setMessage('')
    try {
      const response = await send(endpoint, {
        method: 'POST',
        data: { message: content, recent_questions: turns.slice(-maxRecentQuestions).map((turn) => turn.question) },
        signal: execution.signal,
      })
      if (!execution.signal.aborted) {
        const id = nextId.current++
        setTurns((current) => [...current.slice(1 - maxTurns), { id, question: content, response }])
      }
    } catch (failure) {
      if (controller.current === execution) {
        const limited = failure.status === 429
        if (limited) setRetryAt(Date.now() + retryDelay(failure.retryAfter))
        setError({
          question: content,
          retryable: timedOut || limited || failure.status === 0 || failure.status >= 500,
          message: timedOut ? 'La consulta demoró demasiado. Intentá nuevamente.' : failure.message,
        })
        setMessage(content)
      }
    } finally {
      window.clearTimeout(timeout)
      if (controller.current === execution) {
        controller.current = null
        setPending('')
      }
    }
  }

  return <div className="chat-assistant">
    {open && <section className="chat-window" id="plusbar-chat" aria-labelledby="plusbar-chat-title"
      onKeyDown={(event) => { if (event.key === 'Escape') close() }}>
      <header className="chat-header">
        <h2 id="plusbar-chat-title">PlusTender</h2>
        <div className="chat-controls">
          {(turns.length > 0 || pending) && <button type="button" className="button secondary" onClick={clear}>Limpiar</button>}
          <button type="button" className="button secondary" onClick={close} aria-label="Cerrar asistente">Cerrar</button>
        </div>
      </header>
      <div className="chat-conversation" ref={conversation} role="log" aria-live="polite" aria-label="Conversación">
        {!turns.length && <p className="chat-intro">Preguntá por recetas, productos o alternativas sin alcohol. Evitá compartir datos personales.</p>}
        {turns.map((turn) => <div key={turn.id} className="chat-turn">
          <p className="chat-question"><span className="chat-visually-hidden">Vos: </span>{turn.question}</p>
          <Reply response={turn.response} onNavigate={close} />
        </div>)}
        {pending && <>
          <p className="chat-question">{pending}</p>
          <p className="muted" role="status">Consultando…</p>
        </>}
        {error && <p className="feedback error" role="alert">{error.message}</p>}
        {!!retryAt && !error && <p className="muted" role="status">Esperá antes de volver a enviar una consulta.</p>}
      </div>
      <form className="chat-form" onSubmit={submit}>
        <label className="chat-visually-hidden" htmlFor="plusbar-chat-input">Tu consulta</label>
        <input ref={input} id="plusbar-chat-input" value={message} onChange={(event) => setMessage(event.target.value)}
          placeholder="Escribí tu consulta…" maxLength={400} autoComplete="off" required disabled={!!pending} />
        <button className="button primary" type="submit" disabled={!canSend}>
          {sameFailedQuestion && error.retryable ? 'Reintentar' : 'Enviar'}
        </button>
      </form>
    </section>}
    <button ref={launcher} type="button" className="button primary chat-launcher" aria-expanded={open}
      aria-controls={open ? 'plusbar-chat' : undefined} onClick={() => open ? close() : setOpen(true)}>
      PlusTender
    </button>
  </div>
}

export default function ChatAssistant() {
  const { user, authenticatedRequest } = useAuth()
  const scope = user ? `${user.id}:${user.birth_date}` : 'visitor'
  return <ChatPanel key={scope} send={user ? authenticatedRequest : request} />
}
