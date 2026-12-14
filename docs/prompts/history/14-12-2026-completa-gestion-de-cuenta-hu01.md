# HU01 — Gestión de cuenta y acceso

- Fecha: 14-12-2026
- Rama: `feat/hu01-user-management`
- Historia funcional: [PO-6 en Jira](https://lautarotonini-1786390720057.atlassian.net/browse/PO-6).

## Problema

El backend ya permitía registrar usuarios mayores de edad e iniciar sesión con JWT. Faltaban la edición del perfil, la gestión de direcciones y las pantallas de cuenta.

## Objetivo

Completar el flujo de gestión de cuenta de la HU01 con aislamiento entre usuarios, documentación y pruebas.

## Prompt original

```markdown
## Problema

PlusBar Online dispone de un sistema de registro, validación de mayoría de edad e inicio de sesión mediante JWT, pero todavía no cuenta con todas las funcionalidades necesarias para completar la HU01 de gestión de usuarios.

## Objetivo

Completar la HU01 implementando las funcionalidades pendientes del frontend y backend, permitiendo que los usuarios gestionen su cuenta, sesión, datos personales y direcciones.

## Instrucciones

### Análisis inicial

- Comprueba que la rama actual sea feat/hu01-user-management.
- Lee AGENTS.md.
- Analiza la arquitectura y las funcionalidades existentes.
- Consulta la documentación de la HU01.
- Identifica las funcionalidades pendientes y reutiliza las implementaciones existentes.

### Backend

- Completa las funcionalidades pendientes de registro y autenticación si fuera necesario.
- Implementa la consulta y modificación de los datos personales del usuario autenticado.
- Implementa el modelo de direcciones asociado al usuario.
- Genera las migraciones necesarias.
- Implementa los endpoints para consultar, agregar, modificar y eliminar direcciones.
- Valida los datos recibidos.
- Garantiza que cada usuario solamente pueda acceder y modificar sus propios datos y direcciones.
- Documenta los endpoints mediante Swagger.

### Frontend

- Implementa las páginas de registro e inicio de sesión.
- Integra los formularios con la API REST.
- Implementa la gestión centralizada del estado de autenticación.
- Gestiona los tokens JWT de forma segura.
- Implementa el cierre de sesión.
- Implementa rutas protegidas mediante React Router.
- Gestiona los tokens expirados y las sesiones inválidas.
- Implementa una página de perfil.
- Permite consultar y modificar los datos personales.
- Implementa una interfaz para gestionar las direcciones del usuario.
- Muestra mensajes de error, confirmación y estados de carga.
- Implementa una interfaz responsive, coherente y reutilizable.

### Validaciones

- Implementa las pruebas necesarias para las nuevas funcionalidades.
- Comprueba el funcionamiento completo del registro e inicio de sesión.
- Comprueba la validación de mayoría de edad.
- Comprueba la edición de datos personales.
- Comprueba la gestión de direcciones.
- Comprueba que un usuario no pueda acceder a los datos privados de otro.
- Comprueba la comunicación entre frontend, backend y MySQL.
- Ejecuta las validaciones establecidas en AGENTS.md.

## Condiciones

- Respeta AGENTS.md.
- Respeta los criterios de aceptación de la HU01.
- Mantén la arquitectura modular existente.
- No dupliques funcionalidades ya implementadas.
- No instales dependencias innecesarias.
- Utiliza exclusivamente pnpm para el frontend.
- No expongas contraseñas, hashes, tokens ni credenciales.
- No permitas que los usuarios modifiquen atributos administrativos.
- Mantén la validación de mayoría de edad al modificar los datos personales.
- No elimines datos existentes de la base de datos.
- No implementes funcionalidades correspondientes a otras historias de usuario.
- Si una validación falla, informa el error y corrígelo antes de continuar.
- Registra los prompts utilizados.
- Incluye el registro correspondiente en cada commit.
- Organiza los cambios en commits atómicos.
- Solicita autorización antes de realizar cada commit.
- No modifiques los registros después del último commit únicamente para añadir identificadores.
- No ejecutes push ni merge.

## Resultado esperado

La HU01 debe quedar completamente implementada, con frontend y backend integrados, gestión de usuarios funcional, pruebas automatizadas, documentación actualizada y cambios organizados en commits atómicos.

Al finalizar, informa:

- Funcionalidades implementadas.
- Criterios de aceptación cumplidos.
- Archivos modificados.
- Pruebas realizadas y resultados.
- Commits generados.
- Funcionalidades pendientes, si existen.
- Estado final del directorio de trabajo.
```

## Solución implementada

- La API permite actualizar los cuatro datos personales vía `PUT /api/v1/auth/me`. Reutiliza la validación de correo y mayoría de edad y restringe los campos modificables.
- La migración `b61a3d881c43` incorpora `addresses`. La API consulta y modifica únicamente las direcciones del titular autenticado y conserva internamente las filas dadas de baja.
- React Router protege las pantallas de cuenta. El frontend registra usuarios, inicia sesión, edita perfil y direcciones, y cierra la sesión local. Mantiene el token en memoria y atiende el vencimiento y las respuestas `401`.
- El registro sigue disponible en desarrollo y cuenta con una opción explícita para habilitarlo en producción.

## Archivos afectados

- Backend: `backend/.env.example`, `backend/README.md`, `backend/app/{config,main}.py`, `backend/app/api/{auth,addresses,router}.py`, `backend/app/models/{__init__,address}.py`, `backend/app/repositories/{addresses,users}.py`, `backend/app/schemas/{addresses,registration,users}.py`, `backend/app/services/{age,profile,registration}.py`, `backend/migrations/versions/b61a3d881c43_create_addresses.py`, `backend/tests/{test_account_management,test_registration}.py`.
- Frontend: `frontend/README.md`, `frontend/package.json`, `frontend/src/{App.jsx,App.css,index.css,main.jsx}`, `frontend/src/api/{client,health}.js`, `frontend/src/auth/{AuthProvider.jsx,RequireAuth.jsx,context.js}`, `frontend/src/components/{AccountLayout.jsx,Feedback.jsx,FormFields.jsx,personalFields.js}`, `frontend/src/pages/{AddressesPage,CredentialsPage,HomePage,ProfilePage}.jsx`, `frontend/tests/api-client.test.js`.
- Registro: `docs/prompts/history/14-12-2026-completa-gestion-de-cuenta-hu01.md`.

## Validaciones realizadas

- `python -m compileall app` y `python -m pytest` desde `backend/`. Pasaron 61 pruebas.
- `pnpm lint`, `pnpm test` y `pnpm build` desde `frontend/`. Pasaron las tres pruebas del cliente. PowerShell bloqueó el lanzador `pnpm.ps1`; se usó `pnpm.cmd` para las tres validaciones.
- La generación de SQL de Alembic para MySQL incluyó el índice y la clave foránea de direcciones.
- En Edge se verificó el flujo completo con Vite, FastAPI y una instancia temporal de MySQL 8.0. La migración preservó un usuario existente. Se comprobaron el rechazo de menores, el alta y login de una cuenta, la edición del perfil, la gestión de direcciones, el aislamiento entre cuentas, el cierre de sesión y la redirección tras un `401`. La interfaz se comprobó a 390 px y no se detectaron JWT ni datos del perfil en Web Storage.
- En el primer intento, la prueba de navegador exigía que Web Storage estuviera completamente vacío. Se corrigió esa comprobación para buscar valores de autenticación y del perfil, y la segunda ejecución pasó.
- `git diff --check` finalizó sin errores de espacios en blanco.

## Resultado obtenido

La implementación cubre el registro, la unicidad del correo, el inicio y cierre local de sesión y la edición de perfil y direcciones descritos en PO-6.

## Aprobaciones del desarrollador

- El 14-12-2026, el desarrollador autorizó el commit de backend con la respuesta «Si».
- El 14-12-2026, el desarrollador autorizó el commit de frontend con la respuesta «Si».

## Commits realizados

- Backend: `feat(backend): agrega edición de perfil y gestión de direcciones`.
- Frontend: `feat(frontend): integra la gestión de cuenta de la hu01`.
