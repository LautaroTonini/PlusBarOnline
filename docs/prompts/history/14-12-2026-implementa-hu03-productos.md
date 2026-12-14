# HU03 · Gestión administrativa de productos

- **Fecha** 14-12-2026
- **Rama** `feat/hu03-product-management`
- **Problema** PlusBar necesitaba operaciones administrativas sobre ficha de producto, stock y promociones.
**Objetivo:** implementar el panel y la API de HU03, reutilizar los modelos del catálogo y conservar la separación entre clientes y operadores.

## Prompt delegado

```text
Implement HU03 from user's master prompt in independent worktree C:/Users/norma/OneDrive/Documentos/python2/PlusBar/build/worktrees/hu03-product-management (branch feat/hu03-product-management). Mandatory workdir on every command, absolute paths in patches or workdir-aware writes. Read AGENTS.md. Jira PO-8 + PO-19–23 verified, master includes required validation and admin-only controls. HU02 owns shared backend/app/models/catalog.py Product(id,name,description nullable,image_url nullable,category,brand,price Decimal Numeric(12,2),stock,is_active,is_alcoholic) and Promotion(id,product_id,discount_percent int 1–100,starts_at,ends_at UTC naive); migration c20400000002. Implement against that contract and I will copy shared prerequisites once ready; do not duplicate those models. You own admin role migration d30400000003 down c20400000002, add User.is_admin default false, no self-registration privilege, only server/operator bootstrap via CLI for an existing account with no default credentials, auth dependency backend/app/api/admin_dependencies.py get_admin_user (401 when unauthenticated, 403 for customer), and preserve HU01. Profile GET role can be included via UserResponse if existing tests adjusted rather than allowing edits. Admin product endpoints /api/v1/admin/products et al, safe inventory updates with DB row locks or atomic updates and promotions reflecting catalog. React default ProductAdminPage.jsx with /admin/productos, optionally AdminGate.jsx for shared routing and notify me. Local wiring allowed in App.jsx and API router; coordinator will consolidate. Own feature documentation e.g. docs/hu03-product-management.md, tests and prompt record reproducing this exact delegated prompt, linking Jira/master record docs/prompts/history/14-12-2026-implementa-hu02-hu05.md. Use root backend/.venv Python with workdir set; pnpm.cmd only for frontend, prefer offline frozen install in your checkout. No staging, commits, push, merges, resets or changes outside your worktree. Return real files/validation/known issues and proposed commit. Send progress proactively.
```

[Prompt maestro](14-12-2026-implementa-hu02-hu05.md) · [HU03 en Jira](https://lautarotonini-1786390720057.atlassian.net/browse/PO-8)

## Solución

- Rol persistente `is_admin` protegido mediante la dependencia `get_admin_user`. Un comando de operador permite conceder o revocar el rol de una cuenta existente. Se reutiliza el JWT de HU01.
- API administrativa para listar, registrar, editar, activar y desactivar productos, aplicar ajustes de inventario y consultar y crear promociones. El ajuste de inventario es una sola actualización condicional. Se reutilizan las tablas y reglas de precios de HU02.
- Panel React con formularios, paginación, validación y estados de carga, error y éxito.

## Archivos

- Backend: `backend/app/admin_role.py`, `backend/app/api/admin_dependencies.py`, `backend/app/api/admin_products.py`, `backend/app/api/router.py`, `backend/app/models/__init__.py`, `backend/app/models/user.py`, `backend/app/repositories/product_admin.py`, `backend/app/schemas/product_admin.py`, `backend/app/schemas/users.py`, `backend/migrations/versions/d30400000003_add_user_admin_role.py`, `backend/tests/test_product_admin.py` y `backend/tests/test_registration.py`.
- Frontend: `frontend/src/App.jsx`, `frontend/src/api/productAdmin.js`, `frontend/src/auth/AdminGate.jsx`, `frontend/src/components/ProductAdminEditor.jsx`, `frontend/src/pages/ProductAdminPage.css`, `frontend/src/pages/ProductAdminPage.jsx` y `frontend/tests/product-admin.test.js`.
- Documentación: `docs/hu03-product-management.md` y este registro.
- Prerrequisitos copiados desde HU02 en el worktree: modelo, precios y migración del catálogo. Permanecen dentro del alcance de HU02.

## Validaciones y resultado

La API y el panel se implementaron en el worktree independiente. Se verificaron accesos 401 y 403, revocación con sesión iniciada, alta, edición, visibilidad, límites de inventario y validación de promociones. El primer intento de instalación delegada de pnpm encontró acceso denegado al candado de la caché; el coordinador preparó las dependencias existentes y luego se ejecutaron las validaciones locales.

- Backend: `python -m compileall -q app` y `python -m pytest -q`, 64 pruebas aprobadas.
- Alembic: `python -m alembic upgrade head --sql` generó SQL MySQL desde la revisión base hasta `d30400000003` con `is_admin` falso y no nulo.
- Frontend: `pnpm.cmd lint`, `pnpm.cmd test` y `pnpm.cmd build` completados. Se aprobaron seis pruebas de Node.
- `git diff --check` sin incidencias. La ejecución integrada con MySQL y catálogo se reserva al worktree de auditoría.

## Aprobaciones y commits

El desarrollador autorizó los commits de HU02 a HU05 y su integración en el mensaje de seguimiento registrado en el prompt maestro. `feat(backend): incorpora la gestión administrativa del catálogo`.
