import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router'
import { getCatalog, getCatalogFilters } from '../api/catalog.js'
import ProductCard from '../components/ProductCard.jsx'
import './CatalogPage.css'

const emptyFilters = { q: '', category: '', brand: '', min_price: '', max_price: '', sort: '' }

export default function CatalogPage({ renderProductAction }) {
  const [searchParams] = useSearchParams()
  const initialSearch = searchParams.get('q')?.trim().slice(0, 150) ?? ''
  return <CatalogResults key={initialSearch} initialSearch={initialSearch} renderProductAction={renderProductAction} />
}

function CatalogResults({ initialSearch, renderProductAction }) {
  const [search, setSearch] = useState(initialSearch)
  const [query, setQuery] = useState({ filters: { ...emptyFilters, q: initialSearch }, offset: 0 })
  const [options, setOptions] = useState({ categories: [], brands: [] })
  const [optionsError, setOptionsError] = useState(false)
  const [optionsAttempt, setOptionsAttempt] = useState(0)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [rangeError, setRangeError] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    getCatalogFilters(controller.signal)
      .then(setOptions)
      .catch(() => {
        if (!controller.signal.aborted) setOptionsError(true)
      })
    return () => controller.abort()
  }, [optionsAttempt])

  useEffect(() => {
    const controller = new AbortController()
    getCatalog(query.filters, query.offset, controller.signal)
      .then((page) => {
        if (!controller.signal.aborted) setResult(page)
      })
      .catch((failure) => {
        if (!controller.signal.aborted) setError(failure.message)
      })
    return () => controller.abort()
  }, [query])

  function load(filters, offset = 0) {
    setRangeError('')
    setError('')
    setResult(null)
    setQuery({ filters, offset })
  }

  function applyFilters(event) {
    event.preventDefault()
    const filters = Object.fromEntries(new FormData(event.currentTarget))
    if (filters.min_price && filters.max_price && Number(filters.min_price) > Number(filters.max_price)) {
      setRangeError('El precio mínimo debe ser menor o igual al precio máximo.')
      return
    }
    load(filters)
  }

  return (
    <section className="catalog">
      <h1>Catálogo</h1>
      <form className="catalog-filters panel" aria-label="Filtros del catálogo" onSubmit={applyFilters}
        onReset={() => { setSearch(''); load(emptyFilters) }}>
        <label className="field catalog-search">
          Buscar por nombre
          <input type="search" name="q" maxLength="150" value={search} onChange={(event) => setSearch(event.target.value)} />
        </label>
        <label className="field">
          Categoría
          <select name="category">
            <option value="">Todas</option>
            {options.categories.map((category) => <option key={category}>{category}</option>)}
          </select>
        </label>
        <label className="field">
          Marca
          <select name="brand">
            <option value="">Todas</option>
            {options.brands.map((brand) => <option key={brand}>{brand}</option>)}
          </select>
        </label>
        <label className="field">
          Precio mínimo
          <input type="number" name="min_price" min="0" max="9999999999.99" step="0.01" />
        </label>
        <label className="field">
          Precio máximo
          <input type="number" name="max_price" min="0" max="9999999999.99" step="0.01" />
        </label>
        <label className="field">
          Ordenar por
          <select name="sort">
            <option value="">Nombre</option>
            <option value="price_asc">Menor precio</option>
            <option value="price_desc">Mayor precio</option>
          </select>
        </label>
        <div className="actions catalog-filter-actions">
          <button type="submit" className="button primary">Aplicar filtros</button>
          <button type="reset" className="button secondary">Limpiar filtros</button>
        </div>
      </form>
      {rangeError && <p className="feedback error" role="alert">{rangeError}</p>}
      {optionsError && (
        <div className="catalog-feedback">
          <p role="status" className="muted">No se pudieron cargar las categorías y marcas.</p>
          <button type="button" className="button secondary" onClick={() => {
            setOptionsError(false)
            setOptionsAttempt((attempt) => attempt + 1)
          }}>Reintentar filtros</button>
        </div>
      )}
      <section className="catalog-results" aria-label="Productos" aria-busy={!result && !error}>
        {!result && !error && <p role="status" className="panel">Cargando productos…</p>}
        {error && (
          <div className="catalog-feedback panel">
            <p role="alert">{error}</p>
            <button type="button" className="button secondary" onClick={() => load(query.filters, query.offset)}>Reintentar catálogo</button>
          </div>
        )}
        {result?.total === 0 && <p role="status" className="panel">No encontramos productos para estos filtros.</p>}
        {result?.total > 0 && (
          <>
            <p className="muted" role="status">{result.total === 1 ? '1 producto' : `${result.total} productos`}</p>
            <div className="catalog-grid">
              {result.items.map((product) => <ProductCard key={product.id} product={product} renderProductAction={renderProductAction} />)}
            </div>
            {(query.offset > 0 || query.offset + result.limit < result.total) && (
              <nav className="actions catalog-pagination" aria-label="Páginas del catálogo">
                <button type="button" className="button secondary" disabled={query.offset === 0}
                  onClick={() => load(query.filters, Math.max(0, query.offset - result.limit))}>Anterior</button>
                <button type="button" className="button secondary" disabled={query.offset + result.limit >= result.total}
                  onClick={() => load(query.filters, query.offset + result.limit)}>Siguiente</button>
              </nav>
            )}
          </>
        )}
      </section>
    </section>
  )
}
