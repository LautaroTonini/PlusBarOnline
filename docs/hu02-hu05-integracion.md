# Integración de HU02 a HU05

La aplicación integrada está en `build/worktrees/integration`, sobre la rama `test/integration`. Usa React, FastAPI y MySQL. La revisión base `a29c164` ya contiene la HU01.

| Historia | Funcionalidad disponible | Fuente y documentación |
| --- | --- | --- |
| HU02 | Catálogo público con búsqueda, filtros, orden por precio final, promociones y disponibilidad | [PO-7](https://lautarotonini-1786390720057.atlassian.net/browse/PO-7) · [Catálogo](hu02-catalog.md) |
| HU03 | Panel administrativo con productos, activación, inventario y promociones | [PO-8](https://lautarotonini-1786390720057.atlassian.net/browse/PO-8) · [Administración](hu03-product-management.md) |
| HU04 | Carrito, entrega o retiro, confirmación idempotente, historial privado y estados administrados | [PO-9](https://lautarotonini-1786390720057.atlassian.net/browse/PO-9) · [Compras](hu04-orders.md) |
| HU05 | Asistente con historial en memoria, recetas, alternativas sin alcohol y productos verificados | [PO-10](https://lautarotonini-1786390720057.atlassian.net/browse/PO-10) · [Asistente](hu05-chatbot.md) |

## Activación local

Configurá MySQL y JWT según la [guía del backend](../backend/README.md), aplicá `python -m alembic upgrade head` desde `backend/` y seguí la [guía de Vite](../frontend/README.md). Para administrar productos y pedidos, asigná el rol a una cuenta existente con `python -m app.admin_role grant correo@example.com`. El catálogo muestra el inventario real cargado por administración.

El checkout registra el método elegido y conserva el pago pendiente. El asistente funciona con las recetas locales y el catálogo. El proveedor HTTPS opcional requiere URL, modelo y clave de un servicio aprobado. Sus pruebas usaron transporte simulado sin hacer llamadas externas. Los límites del chat se aplican por proceso.

## Rutas REST

Todas las rutas se sirven bajo `/api/v1`. Swagger está disponible en `/docs`.

| Acceso | Rutas |
| --- | --- |
| Público | `GET /products`, `GET /products/filters`, `POST /chat/messages` con Bearer opcional |
| Cuenta autenticada | `GET /cart`, `POST /cart/items`, `PUT/DELETE /cart/items/{product_id}`, `GET/POST /orders`, `GET /orders/{order_id}` |
| Administración | `GET/POST /admin/products`, `PUT /admin/products/{id}`, `PUT /admin/products/{id}/status`, `POST /admin/products/{id}/stock-adjustments`, `GET/POST /admin/products/{id}/promotions`, `GET /admin/orders`, `GET /admin/orders/{id}`, `PATCH /admin/orders/{id}/status` |

## Integración posterior a la aprobación

1. HU02 incorpora el catálogo y la revisión `c20400000002`.
2. HU03 se integra sobre HU02 e incorpora `d30400000003` para el rol administrativo.
3. HU04 se integra sobre HU03 e incorpora `e40400000004` para carrito y pedidos.
4. HU05 depende del catálogo. Puede integrarse después de HU02 o junto con HU04. Su configuración se combina con los métodos CORS de compras.
5. La integración consolida los routers, las rutas React, la prueba transversal y el informe. Las copias de dependencias en los worktrees sirven para validar cada tarea y se incluyen solo en el commit del worktree que las posee.

El modelo de catálogo se contrastó con los criterios de Jira. El UML original no estaba adjunto a las fichas ni disponible entre los archivos versionados, así que queda pendiente contrastarlo directamente.

## Archivos de la copia integrada

- `backend/` — `.env.example`, `requirements-dev.txt`, `requirements.txt`.
- `backend/app/` — `admin_role.py`, `config.py`, `main.py`.
- `backend/app/api/` — `admin_dependencies.py`, `admin_products.py`, `catalog.py`, `chat.py`, `orders.py`, `router.py`.
- `backend/app/models/` — `__init__.py`, `catalog.py`, `orders.py`, `user.py`.
- `backend/app/repositories/` — `catalog.py`, `product_admin.py`.
- `backend/app/schemas/` — `catalog.py`, `chat.py`, `orders.py`, `product_admin.py`, `users.py`.
- `backend/app/services/` — `chat.py`, `chat_limits.py`, `chat_provider.py`, `chat_recipes.py`, `orders.py`, `pricing.py`.
- `backend/migrations/versions/` — `c20400000002_create_catalog.py`, `d30400000003_add_user_admin_role.py`, `e40400000004_create_orders.py`.
- `backend/tests/` — `test_catalog.py`, `test_chat.py`, `test_commerce_flow.py`, `test_orders.py`, `test_product_admin.py`, `test_registration.py`.
- `docs/` — `hu02-catalog.md`, `hu02-hu05-auditoria.md`, `hu02-hu05-integracion.md`, `hu03-product-management.md`, `hu04-orders.md`, `hu05-chatbot.md`.
- `docs/prompts/history/` — `14-12-2026-audita-hu02-hu05.md`, `14-12-2026-implementa-hu02-catalogo.md`, `14-12-2026-implementa-hu02-hu05.md`, `14-12-2026-implementa-hu03-productos.md`, `14-12-2026-implementa-hu04-pedidos.md`, `14-12-2026-implementa-hu05-asistente.md`.
- `frontend/src/` — `App.css`, `App.jsx`.
- `frontend/src/api/` — `catalog.js`, `productAdmin.js`.
- `frontend/src/auth/` — `AdminGate.jsx`.
- `frontend/src/components/` — `CatalogActions.jsx`, `ChatAssistant.css`, `ChatAssistant.jsx`, `ProductAdminEditor.jsx`, `ProductCard.jsx`.
- `frontend/src/orders/` — `OrderCards.jsx`, `OrderTotals.jsx`, `orders.css`, `presentation.js`.
- `frontend/src/pages/` — `CartPage.jsx`, `CatalogPage.css`, `CatalogPage.jsx`, `OrderAdminPage.jsx`, `OrdersPage.jsx`, `ProductAdminPage.css`, `ProductAdminPage.jsx`.
- `frontend/tests/` — `catalog.test.js`, `product-admin.test.js`.

La [auditoría](hu02-hu05-auditoria.md) contiene la matriz de criterios y las validaciones independientes.
