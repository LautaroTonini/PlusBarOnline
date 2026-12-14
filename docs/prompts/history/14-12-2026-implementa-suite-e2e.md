# Suite Playwright para PlusBar Online

- Fecha: 14-12-2026
- Rama: `test/e2e`
- Problema: las historias disponían de pruebas de módulos y API, con cobertura pendiente de los flujos completos en navegadores.
- Objetivo: probar HU01 a HU05 con Playwright en tres motores y tres tamaños, con MySQL exclusivo y Gemini simulado.

## Prompt original del desarrollador

```text
Implementa una suite completa de pruebas End-to-End para PlusBar Online utilizando Playwright.

**Preparación**

- Lee AGENTS.md.
- Revisa el estado actual de main y las cinco historias de usuario.
- Crea la rama test/e2e desde main actualizado.
- Utiliza subagentes especializados en autenticación, catálogo, administración, pedidos y PlusTender.
- Reutiliza las pruebas existentes.
- Utiliza pnpm para el frontend.
- Utiliza una base de datos MySQL exclusiva para pruebas, separada de la base de datos principal.

**HU01 — Gestión de usuarios**

- Registro válido.
- Rechazo de correos duplicados.
- Validación de mayoría de edad.
- Validación de contraseñas según las reglas actuales.
- Inicio y cierre de sesión.
- Persistencia y expiración de sesión.
- Modificación de datos personales.
- Gestión de direcciones.
- Protección de rutas privadas.

**HU02 — Catálogo**

- Visualización del catálogo sin autenticación.
- Búsqueda por nombre.
- Filtros por categoría, marca y precio.
- Ordenamiento ascendente y descendente.
- Visualización de promociones vigentes.
- Productos agotados.
- Exclusión de productos desactivados.

**HU03 — Administración**

- Acceso exclusivo para administradores.
- Creación y edición de productos.
- Desactivación de productos.
- Actualización de precios y stock.
- Rechazo de stock negativo.
- Creación y modificación de promociones.
- Restricción de operaciones administrativas para clientes.

**HU04 — Pedidos**

- Agregar productos al carrito.
- Modificar cantidades.
- Eliminar productos.
- Calcular correctamente subtotales, descuentos y total.
- Seleccionar envío o retiro.
- Seleccionar dirección.
- Seleccionar método de pago.
- Confirmar pedido.
- Descontar stock correctamente.
- Impedir pedidos sin stock suficiente.
- Evitar pedidos duplicados.
- Consultar historial y estado de pedidos.
- Actualizar estados desde el panel administrativo.
- Impedir que un cliente consulte pedidos de otro usuario.

No integrar Mercado Pago, pasarelas de pago, webhooks ni verificación automática de pagos. Mantener la selección del método de pago existente. No marcar pagos como verificados sin una comprobación real.

**HU05 — PlusTender**

- Apertura y cierre del chatbot.
- Envío de mensajes.
- Recomendaciones de productos.
- Recomendaciones de cócteles.
- Alternativas sin alcohol.
- Conservación del contexto.
- Visualización de productos recomendados.
- Manejo de errores y límites de solicitudes.
- Funcionamiento del fallback local.
- Utilizar mocks de Gemini para evitar consumir la cuota de Google AI Studio.

**Compatibilidad**

Ejecuta pruebas en:

- Chromium.
- Firefox.
- WebKit.
- Resoluciones de escritorio.
- Resoluciones de tablet.
- Resoluciones de dispositivos móviles.

**Automatización**

- Configura Playwright.
- Utiliza fixtures reutilizables.
- Genera datos de prueba independientes.
- Evita dependencias entre pruebas.
- Genera capturas de pantalla, videos y trazas cuando una prueba falle.
- Genera informes HTML.
- Configura scripts en package.json.
- Integra las pruebas en GitHub Actions.
- Protege las credenciales mediante variables de entorno y GitHub Secrets.

**Restricciones**

- No elimines ni modifiques datos de la base de datos principal.
- No realices operaciones de pago reales.
- No desactives validaciones para conseguir que las pruebas pasen.
- No ocultes errores ni omitas pruebas fallidas.
- Corrige errores de implementación detectados y documenta cada corrección.

**Documentación**

- Actualiza el README.
- Documenta cómo ejecutar las pruebas.
- Documenta los casos de prueba por historia de usuario.
- Registra los prompts realmente utilizados por el agente principal y los subagentes según AGENTS.md.

Ejecuta todas las pruebas del backend, frontend y End-to-End.

Realiza commits atómicos siguiendo Conventional Commits y solicita autorización antes de cada commit.

No realices push ni merge sin autorización.

Al finalizar, presenta un informe con la cantidad de pruebas aprobadas, fallidas, omitidas, errores detectados y correcciones realizadas.
```

## Prompts de asignación

### Autenticación

```text
Implementa los escenarios Playwright de HU01 en frontend/e2e/auth.spec.js desde test/e2e. Cubre registro válido/duplicado/edad/contraseña, sesión UI persistencia/expiración, perfil, direcciones, rutas privadas. Reusa frontend/API reales. Fixture compartida `import { test, expect } from './fixtures.js'` expondrá `account(overrides?)` (crea cuenta en MySQL exclusiva, campos email/password/token/id/first_name/last_name/birth_date), `identity(overrides?)` (solo genera datos válidos), `loginAs(account)` (sesión UI preparada), `api` cliente con baseURL backend, `address(account, overrides?)` (crea dirección) y `expiredToken(account)` (token firmado vencido en harness, sin tocar configuración). Usa `page` normal de Playwright. Si necesitas otro contrato avisa. Eres dueño de ese spec y puedes corregir defectos de producto de HU01, coordinando conmigo antes. Por favor reporta mensajes de coordinación literales, pruebas y hallazgos. No hagas Git ni agregues dependencias.
```

### Catálogo

```text
Nueva tarea. Implementa HU02 Playwright en frontend/e2e/catalog.spec.js. Verifica catálogo anónimo, búsqueda, categoría, marca, precio, ambos órdenes, promociones solo vigentes, agotados y desactivados con datos compartidos independientes por prueba. Importa `test, expect` de `./fixtures.js`; `product(overrides?)` crea por API en MySQL exclusiva y retorna ProductAdminResponse (`id/name/...`), `promotion(product, overrides?)` crea promo por API con fechas UTC relativas (default vigente, 20%), `identity` y `api` base backend si necesarios. Puedes usar `identity().email` o crypto.randomUUID para identificar conjuntos con campos únicos (usa prefijos con letras en nombres), y evita contar catálogo global. Si detectas un defecto de HU02, avisa antes de corregir. Reporta prompts de coordinación literales, hallazgos, cobertura. No hagas Git ni dependencias.
```

### Administración

```text
Implementa HU03 Playwright en frontend/e2e/admin.spec.js. Cubre UI de admin vs cliente, creación, edición, desactivación, precio/stock y rechazo negativo, promociones y restricciones API. Reusa producto existente. Fixture `import { test, expect } from './fixtures.js'` con `account(overrides?)`, `admin` objeto cuenta con id/email/password/token, `loginAs(account)` UI preparada, `product(overrides?)`, `promotion(product, overrides?)`, `identity()`, `api` base backend; `headers(account)` import util si quieres. Si edición de promoción aún no existe en HU03, confirma API/UI y avisa; no implementes un feature nuevo sin coordinar, puedes corregir defectos relacionados dentro de tu área. Reporta prompts de coordinación literales, cobertura y hallazgos. No hagas Git ni dependencias.

Sí, implementa la modificación real de promociones en HU03 tal como la propones, con control admin y pertenencia al producto, validación existente, pruebas E2E y reutilización de UI/esquema. Anota los archivos y la corrección. Si el entorno te permite, agrega una verificación de regresión en el test backend de HU03 para edición/propiedad. Mantén la separación conceptual con la suite para proponer commits atómicos si conviene.

Mantén la persistencia SPA y descarte al recargar documentados en HU01. Ajusta mediante navegación de la app o una prueba que no recargue la página. El preview ya tiene --bypass-lock.
```

### Pedidos

```text
Implementa HU04 en frontend/e2e/orders.spec.js con Playwright, en la rama actual. Cubre carrito/agregar/modificar/eliminar, importes/stock, envío y retiro, dirección/pago existente, confirmación/idempotencia real, historial/estado admin/privacidad entre usuarios. Usa `import { test, expect, headers } from './fixtures.js'` con `account(overrides?)`, `admin` cuenta, `loginAs(account)` para el page principal, `product(overrides?)`, `promotion(product, overrides?)`, `address(account, overrides?)`, `api` base backend, `identity()`. Datos independientes; evita pagos reales o cambios de verificación. Si detectas defectos existentes de pedidos avísame y corrige solo tras coordinar. Reporta prompts de coordinación literales, cobertura, hallazgos. No hagas Git ni dependencias.

Sí, corrige la precisión de created_at del pedido para que coincida con MySQL y refuerza la regresión de replay. Usa el mismo helper UTC si aplica. Mi backend completo actual empezó antes del cambio y lo repetiré. Documenta archivos/causa. Conserva selección de pago y estado pendiente.
```

### PlusTender

```text
Implementa HU05 Playwright en frontend/e2e/plustender.spec.js: apertura/cierre, mensajes, ingredientes/recetas, alternativas sin alcohol, contexto, tarjetas y fallback/error/429. Fixtures compartidos `import {test, expect, headers} from './fixtures.js'`: `product(overrides?)`, `promotion(product, overrides?)`, `account(overrides?)`, `loginAs(account)`, `api`, `configureChat({mode})` configura en page el cliente de rate-limit único y un modo de mock Gemini del backend de pruebas (`'selection'` por defecto o `'unavailable'`). El mock usa el proveedor real con SDK simulado y selecciona el primer candidato/receta; las rutas UI y MySQL son reales. El límite por cliente de la app de pruebas es 5 llamadas/minuto; llama configureChat para aislar cada caso. Agrega test de error de red via page.route si corresponde sin enmascarar fallback real. Solo eres dueño del spec, coordina si detectas defectos. Reporta prompts literales, casos y validaciones. No hagas Git ni dependencias.
```

## Prompts de coordinación y seguimiento

El desarrollador envió el siguiente seguimiento durante la ejecución:

```text
Continua
```

Coordinación del agente principal con subagentes:

```text
Gracias. Cierra tu turno actual cuando puedas, para liberar una plaza y delegar pedidos a otro especialista.
```

```text
Gracias. Cierra tu turno actual cuando puedas, para liberar una plaza para otro especialista. Luego te pasaré el resultado si detecto errores en ejecución real.
```

```text
Infra y fixtures ya disponibles. Si los navegadores terminaron de descargar puedes correr tu spec Chromium aislando puertos E2E_API_PORT=18082 y E2E_FRONTEND_PORT=15174, E2E_MYSQL_PORT=33517 y E2E_MYSQL_PASSWORD leída de build/plusbar-e2e/db-password sin mostrarla. PLAYWRIGHT_BROWSERS_PATH=build/plusbar-e2e/browsers en ruta absoluta. No te preocupes por `test_commerce_flow.py`, lo tomo yo.
```

```text
Para que no se mezclen informes de las ejecuciones paralelas, añade `--reporter=line --output ../build/e2e-admin-results` al ejecutar tu spec.
```

```text
Config actualizado para compilar y servir un preview de producción aislado por puerto, sin tocar Vite del usuario. Puedes ejecutar ya en tus puertos.
```

```text
Infra disponible. Puedes ejecutar con E2E_API_PORT=18083 y E2E_FRONTEND_PORT=15175, E2E_MYSQL_PORT=33517, E2E_MYSQL_PASSWORD leída desde build/plusbar-e2e/db-password sin mostrarla, PLAYWRIGHT_BROWSERS_PATH absoluto a build/plusbar-e2e/browsers, una vez descargado Chrome. Usa `--reporter=line --output ../build/e2e-chat-results` para aislar el informe.
```

```text
Administración reutilizó 18083/15175 antes de este mensaje; evita esos dos puertos y usa E2E_API_PORT=18084 y E2E_FRONTEND_PORT=15176, por favor.
```

```text
Config actualizado para compilar y servir un preview de producción aislado por puerto, sin tocar Vite del usuario. Puedes ejecutar ya en tus puertos.
```

```text
Agregué --bypass-lock al preview con outDir aislado. Reintenta si tu intento anterior no quedó corriendo.
```

```text
Infra disponible. Puedes ejecutar en puertos E2E_API_PORT=18085 y E2E_FRONTEND_PORT=15177, E2E_MYSQL_PORT=33517 y E2E_MYSQL_PASSWORD leída de build/plusbar-e2e/db-password, PLAYWRIGHT_BROWSERS_PATH a ruta absoluta build/plusbar-e2e/browsers. Usa `--reporter=line --output ../build/e2e-orders-results` para aislar informe.
```

```text
Infra disponible. Puedes ejecutar con E2E_API_PORT=18083 y E2E_FRONTEND_PORT=15175, E2E_MYSQL_PORT=33517, E2E_MYSQL_PASSWORD leída de build/plusbar-e2e/db-password sin mostrarla, PLAYWRIGHT_BROWSERS_PATH a ruta absoluta build/plusbar-e2e/browsers. Usa `--reporter=line --output ../build/e2e-chat-results` para aislar el informe.
```

El subagente de administración consultó:

```text
Confirmé que HU03 solo expone GET/POST `/{product_id}/promotions` y la UI lista promociones o muestra «Nueva promoción». Falta modificación exigida por el usuario. Propongo implementar PUT `/{product_id}/promotions/{promotion_id}` con esquema/repos actuales, UI con acción Editar en lista y pruebas E2E sobre edición real. ¿Me encargo de los archivos HU03 asociados además del spec?
```

El subagente de pedidos consultó:

```text
HU04 detectó defecto real en MySQL: la primera confirmación serializa `created_at` con microsegundos antes de releer la fila; `DATETIME` sin fracciones los descarta y el replay idempotente devuelve otra representación. Propongo asignar `created_at=now.replace(microsecond=0)` solo al guardar el pedido y ampliar la prueba existente de replay para igualdad completa del JSON. ¿Lo aplico en backend/app/services/orders.py y backend/tests/test_orders.py? Avísame también si tu suite está ejecutándose sobre el snapshot previo.
```

La suite inicial detectó que un selector de los filtros no encontraba los elementos accesibles en el navegador; se corrigieron los selectores para roles `combobox`. También detectó un caso frágil que alteraba `history` directamente en WebKit móvil; se sustituyó por comprobaciones de la navegación visible del cliente, la redirección de rutas privadas sin sesión y el rechazo 403 de operaciones administrativas.

## Solución implementada

- Suite reutilizable de 28 escenarios Playwright y matriz de nueve proyectos: Chromium, Firefox y WebKit en escritorio, tablet y móvil.
- Harness backend que utiliza exclusivamente una instancia MySQL aislada y Gemini simulado; añade controles de preparación de datos limitados al proceso E2E.
- Workflow GitHub Actions, documentación de ejecución y actualización del README.
- HU03: edición de promociones con autorización, validación de pertenencia del producto y regresiones backend/frontend.
- HU04: serialización de `created_at` con precisión compatible con MySQL y prueba de replay idempotente.

## Archivos afectados

- `.github/workflows/e2e.yml`, `README.md`, `docs/e2e.md`.
- `backend/e2e_server.py`.
- `backend/app/api/admin_products.py`, `backend/app/repositories/product_admin.py`, `backend/app/services/orders.py`.
- `backend/tests/test_commerce_flow.py`, `backend/tests/test_orders.py`, `backend/tests/test_product_admin.py`.
- `docs/hu03-product-management.md`, `docs/hu04-orders.md`.
- `frontend/eslint.config.js`, `frontend/package.json`, `frontend/pnpm-lock.yaml`, `frontend/playwright.config.js`.
- `frontend/e2e/auth.spec.js`, `catalog.spec.js`, `admin.spec.js`, `orders.spec.js`, `plustender.spec.js`, `fixtures.js`.
- `frontend/src/api/productAdmin.js`, `frontend/src/components/ProductAdminEditor.jsx`.
- `docs/prompts/history/14-12-2026-implementa-suite-e2e.md`.

## Validaciones realizadas

- Backend: `python -m compileall app` y `python -m pytest` — 115 aprobadas.
- Frontend: `pnpm lint`, `pnpm test` — 14 aprobadas, y `pnpm build` — completado.
- Playwright: `pnpm test:e2e --workers=4` contra MySQL de pruebas aislado — 252 aprobadas, 0 fallidas, 0 omitidas, 0 inestables.
- `git diff --check` — sin errores.
- Firefox quedó bloqueado dentro del sandbox en Windows; el diagnóstico y la suite completa fuera del sandbox permitieron ejecutar los nueve proyectos. En CI se ejecutará la matriz Ubuntu configurada, aún no publicada en GitHub.

## Resultado y aprobaciones

- HU01 a HU05 cubiertas en la matriz solicitada; no se hicieron pagos reales ni se usó la base de datos principal.
- La base MySQL desechable y sus credenciales temporales se cerraron/eliminaron; se conservaron los informes generados bajo `build/`.
- No se realizaron commits, push ni merge. La aprobación para el primer commit está pendiente del desarrollador.
- Commit propuesto para la primera unidad atómica: `feat(admin): habilita la edición de promociones`.
