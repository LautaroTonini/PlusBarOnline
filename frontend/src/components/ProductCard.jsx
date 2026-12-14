import { useState } from 'react'
import { formatCatalogPrice } from '../api/catalog.js'

function ProductImage({ src }) {
  const [failed, setFailed] = useState(false)
  if (!src || failed) return <span className="catalog-image-empty">Sin imagen</span>
  return <img src={src} alt="" loading="lazy" decoding="async" referrerPolicy="no-referrer" onError={() => setFailed(true)} />
}

export default function ProductCard({ product, renderProductAction }) {
  const discounted = product.discount_percent > 0
  return (
    <article className="catalog-card">
      <div className="catalog-card-media">
        <ProductImage key={product.image_url} src={product.image_url} />
        {discounted && <span className="catalog-discount">−{product.discount_percent}%</span>}
      </div>
      <div className="catalog-card-body">
        <p className="catalog-product-meta">{product.brand} · {product.category}</p>
        <h2>{product.name}</h2>
        {product.description && <p className="catalog-description">{product.description}</p>}
        <p className="catalog-price">
          {discounted && <del aria-label={`Precio anterior ${formatCatalogPrice(product.price)}`}>{formatCatalogPrice(product.price)}</del>}
          <strong>{formatCatalogPrice(product.final_price)}</strong>
        </p>
        <p className={product.available ? 'catalog-available' : 'catalog-unavailable'}>
          {product.available ? 'Disponible' : 'Sin stock'}
        </p>
        {renderProductAction?.(product)}
      </div>
    </article>
  )
}
