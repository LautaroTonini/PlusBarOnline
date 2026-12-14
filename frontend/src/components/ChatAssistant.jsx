import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router'
import { request } from '../api/client.js'
import { useAuth } from '../auth/context.js'
import './ChatAssistant.css'

const endpoint = '/api/v1/chat/messages'
const formatPrice = new Intl.NumberFormat('es-AR', { style: 'currency', currency: 'ARS' })

function Reply({ response }) {
  return <div className="chat-reply">
    <p>{response.answer}</p>
    {response.recipes.map((recipe) => <article className="chat-card" key={recipe.id}>
      <h3>{recipe.name}</h3>
      <ul>
        {recipe.ingredients.map((ingredient) => <li key={ingredient}>{ingredient}</li>)}
      </ul>
      <p>{recipe.instructions}</p>
    </article>)}
    {response.products.length > 0 && <ul className="chat-products">
      {response.products.map((product) => <li className="chat-card" key={product.id}>
        <h3>{product.name}</h3>
        <p>{product.brand} · {product.category}</p>
        {product.description && <p className="chat-product-description">{product.description}</p>}
        <p>
          <strong>{formatPrice.format(product.price)}</strong>
          {product.discount_percent > 0 && <span> · {product.discount_percent}% de descuento</span>}
        </p>
        <Link to="/catalogo">Ver catálogo</Link>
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
  const [error, setError] = useState('')
  const launcher = useRef(null)
  const input = useRef(null)
  const conversation = useRef(null)
  const controller = useRef(null)
  const nextId = useRef(0)

  useEffect(() => () => controller.current?.abort(), [])
  useEffect(() => {
    if (open) input.current?.focus()
  }, [open])
  useEffect(() => {
    if (open && conversation.current) conversation.current.scrollTop = conversation.current.scrollHeight
  }, [open, turns, pending, error])

  function close() {
    setOpen(false)
    launcher.current?.focus()
  }

  function clear() {
    controller.current?.abort()
    controller.current = null
    setTurns([])
    setPending('')
    setError('')
    setMessage('')
    input.current?.focus()
  }

  async function submit(event) {
    event.preventDefault()
    const content = message.trim()
    if (content.length < 2 || controller.current) return
    const execution = new AbortController()
    controller.current = execution
    setError('')
    setPending(content)
    setMessage('')
    try {
      const response = await send(endpoint, {
        method: 'POST',
        data: { message: content, recent_questions: turns.slice(-4).map((turn) => turn.question) },
        signal: AbortSignal.any([execution.signal, AbortSignal.timeout(20000)]),
      })
      if (!execution.signal.aborted) {
        const id = nextId.current++
        setTurns((current) => [...current.slice(-19), { id, question: content, response }])
      }
    } catch (failure) {
      if (!execution.signal.aborted) {
        setError(failure.name === 'TimeoutError' ? 'La consulta demoró demasiado. Intentá nuevamente.' : failure.message)
        setMessage(content)
      }
    } finally {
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
        <h2 id="plusbar-chat-title">Asistente PlusBar</h2>
        <div className="chat-controls">
          {(turns.length > 0 || pending) && <button type="button" className="button secondary" onClick={clear}>Limpiar</button>}
          <button type="button" className="button secondary" onClick={close} aria-label="Cerrar asistente">Cerrar</button>
        </div>
      </header>
      <div className="chat-conversation" ref={conversation} role="log" aria-live="polite" aria-label="Conversación">
        {!turns.length && <p className="chat-intro">Preguntá por recetas, productos o alternativas sin alcohol.</p>}
        {turns.map((turn) => <div key={turn.id} className="chat-turn">
          <p className="chat-question"><span className="chat-visually-hidden">Vos: </span>{turn.question}</p>
          <Reply response={turn.response} />
        </div>)}
        {pending && <>
          <p className="chat-question">{pending}</p>
          <p className="muted" role="status">Consultando…</p>
        </>}
        {error && <p className="feedback error" role="alert">{error}</p>}
      </div>
      <form className="chat-form" onSubmit={submit}>
        <label className="chat-visually-hidden" htmlFor="plusbar-chat-input">Tu consulta</label>
        <input ref={input} id="plusbar-chat-input" value={message} onChange={(event) => setMessage(event.target.value)}
          placeholder="Escribí tu consulta…" maxLength={400} autoComplete="off" required disabled={!!pending} />
        <button className="button primary" type="submit" disabled={!!pending || message.trim().length < 2}>Enviar</button>
      </form>
    </section>}
    <button ref={launcher} type="button" className="button primary chat-launcher" aria-expanded={open}
      aria-controls={open ? 'plusbar-chat' : undefined} onClick={() => open ? close() : setOpen(true)}>
      Asistente
    </button>
  </div>
}

export default function ChatAssistant() {
  const { user, authenticatedRequest } = useAuth()
  const scope = user ? `${user.id}:${user.birth_date}` : 'visitor'
  return <ChatPanel key={scope} send={user ? authenticatedRequest : request} />
}
