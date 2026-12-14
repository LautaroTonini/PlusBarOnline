# Implementa la HU04

- Fecha: 14-12-2026.
- Rama: `feat/hu04-orders`.
- Historia: [PO-9 — Gestión de compras y entregas de carrito](https://lautarotonini-1786390720057.atlassian.net/browse/PO-9).
- Tarea principal: [registro de coordinación](14-12-2026-implementa-hu02-hu05.md).

## Problema y objetivo

El usuario tiene cuenta y direcciones, pero necesita un carrito y pedidos que vinculen el catálogo con la entrega y la gestión administrativa. La implementación debe asegurar propiedad, vigencia del precio y del stock, y coherencia al confirmar o reintentar.

## Prompt delegado

> Implement HU04 from user's master prompt in independent worktree C:/Users/norma/OneDrive/Documentos/python2/PlusBar/build/worktrees/hu04-orders (branch feat/hu04-orders). Set workdir on every command and absolute paths or workdir-aware edits. Read AGENTS.md. Jira PO-9 and PO-24–29 verified. Start independent order/cart schemas, frontend and domain structure while I deliver shared files; no duplicate catalog/admin models. Agreed catalog models backend/app/models/catalog.py Product(id,name,description,image_url,category,brand,price Decimal Numeric(12,2),stock,is_active,is_alcoholic), Promotion(product_id,discount_percent int,starts_at/ends_at UTC naive) and backend/app/services/pricing.py active_discounts(session, product_ids, at=None)->dict[int,int], discounted_price(price, percent)->Decimal. For admin use backend/app/api/admin_dependencies.py get_admin_user. Migration e40400000004 down d30400000003 (admin dep). Checkout needs real transactional row locks/deterministic lock ordering and idempotency per user, server authoritative prices, stock and age check, shipping address ownership/snapshot, pending/unpaid method only, meaningful lifecycle/status and private history. Frontend export default CartPage.jsx, OrdersPage.jsx and OrderAdminPage.jsx (paths /carrito, /pedidos, /admin/pedidos), send me catalog AddToCart seam ASAP (endpoint payload or reusable component). Own docs/hu04-orders.md, tests and prompt record preserving this exact message and linking Jira/master record docs/prompts/history/14-12-2026-implementa-hu02-hu05.md. You may modify local App/api/router/models init for testing; coordinator will consolidate. Use root backend/.venv Python with your workdir; pnpm.cmd only for frontend. Do not stage, commit, merge, reset, push or write outside your checkout. Return actual files, validations, known issues and proposed commit. Report progress proactively.

## Seguimiento del coordinador

> Please address cancellation overflow: if stock+reserved quantity exceeds signed SQL maximum due to later inventory adjustments, respond 409 atomically (allow operator to correct/retry without losing units). Also consider InnoDB gap-lock risk for `.with_for_update()` on an absent (user_id,idempotency_key) order between different user checkouts; customer row lock already serializes same-user operations. I'm preparing real MySQL concurrency smoke.

## Solución y archivos

- API: `backend/app/api/orders.py`. Modelo, validaciones y lógica: `backend/app/{models,schemas,services}/orders.py`.
- Migración: `backend/migrations/versions/e40400000004_create_orders.py`.
- Pantallas: `frontend/src/pages/{CartPage,OrdersPage,OrderAdminPage}.jsx`. Presentación compartida: `frontend/src/orders/`.
- Pruebas: `backend/tests/test_orders.py`. Documentación: [HU04](../../hu04-orders.md).
- La conexión local para pruebas incluye `backend/app/api/router.py`, `backend/app/models/__init__.py`, `backend/app/main.py` y `frontend/src/App.jsx`. La coordinación compone esos archivos con las demás historias.
- El servicio conserva las partidas y la dirección originales. Las escrituras bloquean el usuario y los productos necesarios en MySQL; al cancelar, utiliza una comprobación de desbordamiento antes de reponer. El cliente conserva una confirmación incierta para reintentarla con la misma referencia.

## Validaciones y resultado

- Cinco pruebas de HU04 pasaron en SQLite. Cubren cantidades, aislamiento, reprecificación, idempotencia, instantáneas, validaciones de dirección, stock y edad, flujo administrativo y cancelación con recuperación de stock.
- La compilación de Python y la suite completa del worktree pasaron, con 66 pruebas. El frontend pasó lint, 3 pruebas y la compilación.
- Se verificó una sola revisión de Alembic y se generó SQL para MySQL. El coordinador verificó la migración y metadatos en MySQL 8.0. Dos clientes que intentaron comprar la última unidad recibieron un 201 y un 409. Dos confirmaciones concurrentes con la misma clave devolvieron el mismo pedido y descontaron el stock una sola vez.

## Aprobaciones y commits

El desarrollador autorizó los commits de HU02 a HU05 y su integración en el mensaje de seguimiento registrado en el prompt maestro. `feat(pedidos): incorpora carrito, entregas e historial`.
