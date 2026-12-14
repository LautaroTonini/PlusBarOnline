import { useState } from 'react'

export default function ProductImage({ src, emptyClassName = 'catalog-image-empty' }) {
  const [failed, setFailed] = useState(false)
  if (!src || failed) return <span className={emptyClassName}>Sin imagen</span>
  return <img src={src} alt="" loading="lazy" decoding="async" referrerPolicy="no-referrer" onError={() => setFailed(true)} />
}
