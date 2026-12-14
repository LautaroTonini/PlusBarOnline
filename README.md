# PlusBar Online

PlusBar Online es una tienda web para consultar bebidas, administrar un catálogo y realizar pedidos. Incluye **PlusTender**, un asistente que recomienda recetas y productos del catálogo.

## Tecnologías usadas

- **Frontend:** React, React Router, Vite y JavaScript; pnpm para dependencias y scripts.
- **Backend:** Python, FastAPI, Pydantic y SQLAlchemy.
- **Datos:** MySQL y migraciones con Alembic.
- **Asistente:** Gemini API mediante el SDK oficial `google-genai`, con respuestas locales de respaldo.
- **Pruebas:** pytest, pruebas del frontend y Playwright con Chromium, Firefox y WebKit.
- **Asistente IA** Codex GPT-6-Luna y ChatGPT

## Historias de usuario

- **HU01 — Gestión de usuarios:** registro con validación de edad, inicio y cierre de sesión, perfil y direcciones.
- **HU02 — Catálogo:** consulta pública, búsqueda, filtros, ordenamiento, disponibilidad y promociones.
- **HU03 — Administración:** gestión de productos, precios, inventario, publicación y promociones.
- **HU04 — Pedidos:** carrito, envío o retiro, selección del medio de pago, confirmación e historial.
- **HU05 — PlusTender:** recetas y recomendaciones verificadas con productos y disponibilidad del catálogo.

## Documentación

Para configurar, migrar o ejecutar la API, sigue el [README del backend](backend/README.md).
Para instalar dependencias, iniciar o validar la interfaz, sigue el
[README del frontend](frontend/README.md).

- [Suite E2E: casos, MySQL aislado y ejecución](docs/e2e.md)
- [Catálogo público (HU02)](docs/hu02-catalog.md)
- [Administración de productos (HU03)](docs/hu03-product-management.md)
- [Pedidos (HU04)](docs/hu04-orders.md)
- [PlusTender (HU05)](docs/hu05-chatbot.md)
