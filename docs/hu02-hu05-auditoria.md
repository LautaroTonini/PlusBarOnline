# Auditoría de integración de PlusBar Online

Fecha 14-12-2026. Rama `test/integration`, con base `a29c164` de `origin/main`, que ya incluye HU01. La auditoría se realizó en una copia local de integración. El backend existente es FastAPI con SQLAlchemy, Alembic y MySQL. El frontend usa React y Vite.

## Criterios revisados

| Historia | Evidencia de la revisión | Pendiente externo |
| --- | --- | --- |
| HU01 | Las pruebas de cuenta, edad, autenticación, registro y direcciones siguieron pasando. El coordinador comprobó registro, acceso, edición de perfil, gestión y privacidad de direcciones, cierre de sesión y tratamiento de `401` en Edge con MySQL. | La auditoría se ejecutó con una base temporal. |
| HU02 | Catálogo público con nombre, imagen cuando existe una URL, precio, disponibilidad, búsqueda por nombre, filtros de categoría, marca y precio, orden, paginación, promoción vigente y estados de interfaz. El catálogo usa el precio efectivo para mostrar, filtrar y ordenar. | Comparar clases y relaciones con el UML original cuando se facilite. |
| HU03 | Bearer JWT y comprobación de rol para el panel y las operaciones administrativas. Alta, edición, activación, desactivación, ajuste de inventario y promociones con límites. El stock se ajusta en una sola sentencia condicionada. El catálogo refleja las promociones y la disponibilidad. | Otorgar el rol a una cuenta existente mediante el comando de operador. |
| HU04 | Carrito e historial por titular, cantidades, totales y descuentos calculados por el servidor, dirección propia para envío, retiro, método registrado como pendiente y transiciones administrativas válidas. La confirmación revalida edad y disponibilidad, guarda los precios y la dirección del pedido y realiza la baja de stock en la misma transacción. | Un cobro real queda sujeto a autorización y a la configuración del proveedor correspondiente. |
| HU05 | Widget abajo a la izquierda con historial en la sesión de la interfaz, recetas e ingredientes, alternativas sin alcohol, búsqueda de productos vigentes y relectura de precios y disponibilidad antes de responder. Las cuentas verificadas de mayores de edad pueden recibir sugerencias con alcohol. El servicio limita tamaño, frecuencia, duración y concurrencia de solicitudes al proveedor. | El proveedor en vivo requiere autorización y configuración del servidor. La cuota de solicitudes se mantiene por proceso. |

Los criterios funcionales proceden de [HU01](https://lautarotonini-1786390720057.atlassian.net/browse/PO-6), [HU02](https://lautarotonini-1786390720057.atlassian.net/browse/PO-7), [HU03](https://lautarotonini-1786390720057.atlassian.net/browse/PO-8), [HU04](https://lautarotonini-1786390720057.atlassian.net/browse/PO-9) y [HU05](https://lautarotonini-1786390720057.atlassian.net/browse/PO-10). El diagrama UML original no apareció en los archivos versionados ni en los adjuntos de las historias consultadas.

## Contratos y migraciones

- Catálogo público `GET /api/v1/products` y `GET /api/v1/products/filters`. Los productos y las promociones son modelos compartidos con inventario, pedidos y asistencia.
- Administración `GET` y `POST /api/v1/admin/products`, `PUT /api/v1/admin/products/{product_id}`, `PUT /api/v1/admin/products/{product_id}/status`, `POST /api/v1/admin/products/{product_id}/stock-adjustments` y `GET` y `POST /api/v1/admin/products/{product_id}/promotions`.
- Compra `GET /api/v1/cart`, `POST /api/v1/cart/items`, `PUT` y `DELETE /api/v1/cart/items/{product_id}`, `GET` y `POST /api/v1/orders` y `GET /api/v1/orders/{order_id}`. Administración de pedidos `GET /api/v1/admin/orders`, `GET /api/v1/admin/orders/{order_id}` y `PATCH /api/v1/admin/orders/{order_id}/status`.
- Asistente `POST /api/v1/chat/messages`, público con Bearer opcional para determinar el permiso de sugerencias con alcohol.
- Alembic encontró una sola cabeza, `e40400000004`. La cadena nueva agrega `products` y `promotions` en `c20400000002`, `users.is_admin` con valor inicial falso en `d30400000003`, y `cart_items`, `orders` y `order_items` en `e40400000004`.

## Verificación ejecutada por auditoría

- `python -m compileall app` completó correctamente. La ejecución final de `python -m pytest` aprobó 89 pruebas en 19,37 segundos, incluidas las regresiones de HU01 y el recorrido combinado de catálogo, promociones, inventario y pedidos.
- `pnpm.cmd lint`, `pnpm.cmd test` y `pnpm.cmd build` completaron correctamente, con ocho pruebas JavaScript aprobadas.
- `alembic heads` y `alembic upgrade head --sql` completaron correctamente. Se inspeccionó el SQL MySQL de la cadena, incluido `ALTER TABLE users ADD COLUMN is_admin BOOL NOT NULL DEFAULT false`.
- Se detectó que Swagger declaraba obligatorio el Bearer del chat aunque el endpoint admitía invitados. HU05 añadió la alternativa anónima en OpenAPI y una prueba. Se confirmó que `/docs` y `/openapi.json` responden `200`, que OpenAPI documenta 22 rutas y que el chat ofrece tanto Bearer como acceso anónimo. El catálogo figura como público y las órdenes y operaciones administrativas declaran Bearer.
- Se verificó que una promoción con un desplazamiento horario `-03:00` se normaliza a UTC. Dos entradas que excedían el rango representable al aplicar su desplazamiento se rechazaron como errores de validación.
- Se revisaron las variables de ejemplo y el código de aplicación en busca de formatos comunes de credenciales incorporadas. Las claves de ejemplo están vacías y las conexiones de prueba usan valores efímeros o transporte controlado.

## Verificación independiente del coordinador

- En MySQL 8.0 temporal se aplicaron las migraciones, se comparó el esquema con los modelos y se comprobó la concurrencia. Dos cuentas sobre la última unidad obtuvieron `201` y `409`. Dos confirmaciones concurrentes con la misma clave devolvieron el mismo pedido y descontaron una sola vez.
- El recorrido en Edge con Vite, FastAPI y MySQL verificó HU01, catálogo con una promoción real de la base de prueba, alta en carrito, confirmación, historial, operaciones del asistente como invitado y transición administrativa. Se probaron recetas, una recomendación a partir de productos de esa base y el contexto de conversación. El proveedor externo permaneció desconfigurado.

## Integración y estado

Orden recomendado: HU02 → HU03 → HU04. HU05 puede incorporarse después de HU02. El cableado y las pruebas de integración se incorporan al final. Las dependencias de frontend ya están en el lockfile. `httpx`, que ya se usaba para pruebas, se declara en los requisitos de ejecución del backend para las llamadas opcionales del asistente.

La auditoría preparó este informe y su registro delegado. La aprobación de commits sigue pendiente. La verificación y la preparación se realizaron en el worktree local.
