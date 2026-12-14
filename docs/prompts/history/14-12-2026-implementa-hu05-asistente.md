# Implementación delegada de HU05

- Fecha: 14-12-2026
- Rama: `feat/hu05-chatbot`
- Fuentes: [PO-10](https://lautarotonini-1786390720057.atlassian.net/browse/PO-10), [PO-30](https://lautarotonini-1786390720057.atlassian.net/browse/PO-30), [PO-31](https://lautarotonini-1786390720057.atlassian.net/browse/PO-31), [PO-32](https://lautarotonini-1786390720057.atlassian.net/browse/PO-32) y [PO-33](https://lautarotonini-1786390720057.atlassian.net/browse/PO-33).
- Registro principal: `docs/prompts/history/14-12-2026-implementa-hu02-hu05.md`.

## Problema y objetivo

Agregar un asistente al catálogo que responda consultas sobre productos disponibles, ingredientes y recetas, con alternativas sin alcohol y un proveedor opcional.

## Prompt delegado

```text
Implement HU05 from user master prompt in independent worktree C:/Users/norma/OneDrive/Documentos/python2/PlusBar/build/worktrees/hu05-chatbot (branch feat/hu05-chatbot). Set explicit workdir or absolute paths in every edit. Read AGENTS.md. Jira PO-10 and PO-30–33 verified, UML original not found. Shared catalog prerequisites already copied (models/catalog.py Product fields name,description,image_url,category,brand,price,stock,is_active,is_alcoholic; services/pricing.py active_discounts and discounted_price; migration c204); do not own/duplicate them. Public catalog grounded in real active stock; never show invented price, availability or products, prefer structured verified cards plus safe responses. Use optional configured provider interface (no provider configured in repo, no external requests or charges during verification; positive integration via tests with fake transport only), keep secrets server-only. Implement strong server bounds, timeouts, rate limits and responsible age behavior, verified age from current active JWT user (guests/minors alcohol-free), handle alcohol-free and recipes/ingredients. Use browser memory for chat history, button lower left. Frontend default ChatAssistant.jsx compatible with root AuthProvider; backend name router and config/env additions tell me early. Own feature docs and a prompt record reproducing this exact message with Jira and docs/prompts/history/14-12-2026-implementa-hu02-hu05.md links. Dependencies installed by coordinator; pnpm.cmd, root backend/.venv Python (workdir your backend). Local app/router/models wiring allowed, integration coordinator will combine. No staging, commits, pushes, merges, destructive commands or writes outside your worktree. Return actual results, files, limitations and proposed commit; report progress proactively.
```

## Solución implementada

El widget se abre abajo a la izquierda y conserva el historial en memoria. La API valida tamaño, sesión y edad, aplica cuotas, busca referencias reales y vuelve a consultar precio y stock antes de responder. Un proveedor HTTPS opcional selecciona referencias delimitadas. Sin proveedor o ante una falla se usan el catálogo y las recetas curadas.

## Archivos afectados

- API y servicios: `backend/app/api/chat.py`, `backend/app/schemas/chat.py`, `backend/app/services/chat.py`, `chat_recipes.py`, `chat_limits.py`, `chat_provider.py`.
- Configuración y conexión: `backend/app/config.py`, `backend/app/main.py`, `backend/app/api/router.py`, `backend/app/models/__init__.py`, `backend/.env.example`, `backend/requirements.txt`, `backend/requirements-dev.txt`.
- Interfaz y pruebas: `frontend/src/App.jsx`, `frontend/src/components/ChatAssistant.jsx`, `frontend/src/components/ChatAssistant.css`, `backend/tests/test_chat.py`.
- Documentación: `docs/hu05-chatbot.md` y este registro.

## Validaciones

- Backend: `python -m compileall app` correcto y 72 pruebas de `python -m pytest` aprobadas. Las 11 pruebas de HU05 también se volvieron a ejecutar al ajustar OpenAPI para reflejar que Bearer es opcional.
- Frontend: `pnpm lint`, `pnpm test` (3 pruebas) y `pnpm build` correctos.
- Alembic produjo el SQL de MySQL con la revisión de catálogo compartida. HU05 no incorpora migraciones.
- `git diff --check` correcto. La integración del proveedor se probó exclusivamente con transporte HTTP simulado.

## Resultado

Asistente, consulta de catálogo y recetas, verificación de edad y límites disponibles en el worktree. La configuración efectiva de un proveedor comercial y la comprobación del UML original quedan pendientes. Jira y las reglas de la tarea guiaron la implementación.

## Aprobaciones y commits

El desarrollador autorizó los commits de HU02 a HU05 y su integración en el mensaje de seguimiento registrado en el prompt maestro. `feat(asistente): agrega el chat de catálogo y recetas`.
