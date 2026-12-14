# HU02 · Implementación del catálogo público

- Fecha: 14-12-2026
- Rama: `feat/hu02-catalog`
- Historia: [PO-7](https://lautarotonini-1786390720057.atlassian.net/browse/PO-7)
- Coordinación: [prompt maestro](14-12-2026-implementa-hu02-hu05.md)

## Problema

La aplicación cuenta con gestión de usuarios y direcciones. El catálogo público aún requiere modelos persistentes, consultas filtradas y una interfaz para ver precios, promociones y disponibilidad.

## Objetivo

Entregar HU02 y compartir productos, promociones y reglas de precio con las historias de administración y compras.

## Prompt delegado original

```text
Implement HU02 from the user's original master prompt in your independent worktree C:/Users/norma/OneDrive/Documentos/python2/PlusBar/build/worktrees/hu02-catalog (branch feat/hu02-catalog). Mandatory workdir on every command, absolute paths in patches or use workdir-aware writes; shared cwd is root. Read AGENTS.md in your worktree. PO-7 and PO-15–18 verified in Jira, confirm acceptance from master prompt. UML not found yet. You own shared catalog backend model and pricing. Implement that foundation FIRST and message me immediately when these files are ready so I can copy prerequisites to other worktrees. Exact contract: backend/app/models/catalog.py exports Product(id, name, description nullable, image_url nullable, category, brand, price Numeric(12,2) Decimal, stock int >=0, is_active bool, is_alcoholic bool) and Promotion(id, product_id FK, discount_percent integer 1–100, starts_at and ends_at DateTime UTC naive); catalog migration revision c20400000002 down b61a3d881c43; backend/app/services/pricing.py exports active_discounts(session, product_ids, at=None) -> dict[int,int] with strongest active discount, start inclusive/end exclusive; discounted_price(price: Decimal, discount_percent: int) -> Decimal round half-up 2 decimals. Public GET /api/v1/products with filters, ordered by final displayed price, active-only, include available, final_price, discount_percent and fields; GET /api/v1/products/filters for distinct category and brand. React default CatalogPage.jsx at /catalogo; add-to-cart integration will be handled by coordinator. Local wiring allowed in App.jsx, api/router.py, models/__init__.py; integration coordinator will consolidate. You own feature-specific documentation (e.g. docs/hu02-catalog.md), tests and prompt record. In that record reproduce this delegated prompt exactly, link Jira/master record (docs/prompts/history/14-12-2026-implementa-hu02-hu05.md), findings and validation, no fictitious data. Use root backend/.venv executable with your workdir. For frontend use pnpm.cmd only; consider pnpm install --offline --frozen-lockfile to bootstrap own dependencies, coordinate if blocked. No commits, staging, push, merges, resets or changes outside your worktree. Return actual file paths, validations, known issues and proposed commit. Send me progress proactively.
```

## Seguimiento de coordinación

```text
HU04 confirma POST /api/v1/cart/items con {product_id, quantity: 1}. Deja en tarjetas un seam propio por prop opcional (p. ej. renderProductAction(product)); si es fácil impleméntalo y yo paso handler autenticado al integrar. Conserva catálogo sin login.
```

## Solución

Se incorporaron el modelo compartido de productos y promociones y la revisión Alembic `c20400000002`. Las consultas públicas devuelven productos activos, preservan la visibilidad de los agotados y filtran y ordenan según el precio final con promoción. La página presenta filtros, paginación, estados de carga, error y falta de resultados. La ficha de producto acepta una acción de carrito opcional para la integración.

## Archivos afectados

- Backend: `backend/app/api/catalog.py`, `backend/app/api/router.py`, `backend/app/models/catalog.py`, `backend/app/models/__init__.py`, `backend/app/repositories/catalog.py`, `backend/app/schemas/catalog.py`, `backend/app/services/pricing.py`, `backend/migrations/versions/c20400000002_create_catalog.py`, `backend/tests/test_catalog.py`.
- Frontend: `frontend/src/App.jsx`, `frontend/src/api/catalog.js`, `frontend/src/components/ProductCard.jsx`, `frontend/src/pages/CatalogPage.jsx`, `frontend/src/pages/CatalogPage.css`, `frontend/tests/catalog.test.js`.
- Documentación: `docs/hu02-catalog.md` y este registro.

## Validación y resultado

- La instalación local de pnpm requirió acceso autorizado al almacén del sistema. La instalación offline utilizó el lockfile existente.
- El SQL de Alembic para MySQL incorpora las dos tablas, sus restricciones y los índices del catálogo.
- El backend pasó `python -m compileall app` y `python -m pytest -q` con el entorno virtual del proyecto. Pasaron 69 pruebas, incluidas ocho del catálogo.
- En el frontend pasaron `pnpm.cmd lint`, `pnpm.cmd test` (cinco pruebas) y `pnpm.cmd build`.
- El catálogo incorpora los criterios funcionales de PO-7. El diagrama UML no estuvo disponible al implementar. El modelo se definió según PO-7 y el contrato coordinado. Falta contrastar su forma con un UML original si se facilita.

## Aprobaciones del desarrollador

El desarrollador autorizó los commits de HU02 a HU05 y su integración en el mensaje de seguimiento registrado en el prompt maestro.

## Commits realizados

`feat(catalogo): agrega el catálogo público de productos`
