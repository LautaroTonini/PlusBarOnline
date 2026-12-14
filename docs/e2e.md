# Pruebas End-to-End de PlusBar Online

## Preparación local

Desde `backend/`, prepara el entorno virtual con el intérprete de Python del
proyecto e instala las dependencias de desarrollo.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

Levanta una instancia MySQL 8 exclusiva para las pruebas. El servidor de
Playwright solo usa `127.0.0.1`, un puerto distinto de 3306, el esquema fijo
`plusbar_e2e` y el usuario `plusbar_e2e` con permisos sobre ese esquema. Puedes
usar este contenedor desde PowerShell.

```powershell
$env:E2E_MYSQL_PORT = '33306'
$env:E2E_MYSQL_PASSWORD = [guid]::NewGuid().ToString('N')
$env:MYSQL_PASSWORD = $env:E2E_MYSQL_PASSWORD
docker run --rm --detach --name plusbar-mysql-e2e `
  --publish 127.0.0.1:33306:3306 --env MYSQL_RANDOM_ROOT_PASSWORD=yes `
  --env MYSQL_DATABASE=plusbar_e2e --env MYSQL_USER=plusbar_e2e `
  --env MYSQL_PASSWORD mysql:8.0
Remove-Item Env:MYSQL_PASSWORD
```

Usa la misma sesión de terminal para conservar las variables E2E. Espera a que
MySQL acepte conexiones y, desde `frontend/`, ejecuta lo siguiente.

```powershell
pnpm install --frozen-lockfile
pnpm exec playwright install chromium firefox webkit
pnpm test
pnpm test:e2e
```

En Linux o macOS, usa `.venv/bin/python` y exporta las variables correspondientes
antes de ejecutar pnpm. En Linux, `pnpm exec playwright install --with-deps`
instala también las dependencias de sistema de los navegadores.

`pnpm test:e2e --project=chromium-desktop` ejecuta un proyecto y
`pnpm test:e2e e2e/orders.spec.js` ejecuta una historia en los nueve proyectos.
Los puertos predeterminados de API y frontend son 18081 y 15173. Si necesitas otra
instancia de la suite, puedes usar `E2E_API_PORT` y `E2E_FRONTEND_PORT`.
Usa `pnpm test:e2e:report` para abrir el informe. Los archivos de prueba, las
capturas, los videos y las trazas retenidas ante un fallo se guardan en
`build/playwright-results/`. El informe HTML y el resumen JSON también se
guardan bajo `build/`.

Playwright levanta la API directamente en el entorno virtual, ejecuta las
migraciones existentes y sirve una compilación de Vite en un directorio
aislado. El servidor de pruebas reemplaza la configuración de MySQL del
backend y usa una clave de control efímera para las operaciones de preparación
de administradores y tokens vencidos. Las pruebas crean cuentas, direcciones
y productos únicos. Puedes detener el contenedor de pruebas al finalizar con
`docker stop plusbar-mysql-e2e`.

## Casos por historia

| Historia | Cobertura |
| --- | --- |
| HU01 Gestión de usuarios | Registro, correo duplicado, mayoría de edad, contraseñas inválidas, inicio y cierre de sesión, persistencia durante navegación y expiración, edición de perfil, gestión y privacidad de direcciones y protección de rutas. |
| HU02 Catálogo | Catálogo público, imágenes, búsqueda, filtros por categoría, marca y precio, orden en ambos sentidos por precio final, promociones vigentes y visibilidad según stock y estado. |
| HU03 Administración | Roles de administrador y cliente, alta y edición de fichas, precio, stock válido y negativo, desactivación, alta y edición con fechas de promociones y comprobación en el catálogo. |
| HU04 Pedidos | Carrito, cantidades y eliminación, subtotal, descuentos y total, envío y retiro, dirección y selección de pago pendiente, confirmación e idempotencia, stock, historial privado y transiciones administrativas. |
| HU05 PlusTender | Apertura, cierre, mensajes, recetas, alternativas sin alcohol, tarjetas, historial, error de conexión, límite local y fallback tras un error simulado de Gemini. |

La matriz combina Chromium, Firefox y WebKit con 1440×900, 820×1180 y 390×844.
Las pantallas de tablet y móvil usan entrada táctil. La suite verifica la
selección de métodos de pago y el estado pendiente utilizando los endpoints
existentes. El servidor de prueba ejecuta la estrategia de Gemini con la SDK
simulada y conserva la lectura y validación reales del catálogo.

## GitHub Actions

El workflow `PlusBar E2E` ejecuta backend, frontend y la matriz Playwright en las
pull requests dirigidas a `main` y en los cambios de esa rama. Arranca un
servicio MySQL descartable por ejecución. `E2E_MYSQL_PASSWORD` puede configurarse
en GitHub Secrets. Las ejecuciones sin acceso al secreto usan una contraseña
efímera exclusiva del contenedor del job. El workflow conserva el informe y los
artefactos de fallos como descargas privadas del job. [Playwright en CI](https://playwright.dev/docs/ci-intro)
