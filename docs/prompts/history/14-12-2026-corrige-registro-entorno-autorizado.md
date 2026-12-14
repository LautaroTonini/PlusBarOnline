# Corrección del registro en el entorno autorizado

- Fecha: 14-12-2026
- Rama: `fix/registro-entorno-autorizado`

## Problema y objetivo

El alta quedaba bloqueada por la configuración predeterminada del backend. Se solicitó corregir el flujo en el entorno autorizado y aplicar un mínimo de ocho caracteres con una letra y un carácter especial.

## Prompt original

```markdown
## Problema

Al intentar crear una cuenta en PlusBar Online, aparece el mensaje "El registro no está autorizado en este entorno".

## Objetivo

Identificar y corregir la causa que impide el registro de usuarios.

## Instrucciones

- Lee AGENTS.md.
- Modifica el largo de la contraseña a 8 caracteres con al menos 1 letra y 1 caracter especial
- Localiza el origen exacto del mensaje de error en el frontend y backend.
- Revisa el endpoint de registro y las variables de entorno.
- Identifica la condición que bloquea la creación de cuentas.
- Comprueba si la restricción es intencional o producto de una configuración incorrecta.
- Corrige el problema respetando los criterios de aceptación de la HU01.
- Verifica el registro completo desde el frontend hasta MySQL.
- Ejecuta las pruebas correspondientes.

## Condiciones

- No elimines las validaciones de seguridad.
- Conserva la validación de mayoría de edad.
- Conserva el hash de contraseñas y la validación de correos duplicados.
- No habilites indiscriminadamente el registro en todos los entornos.
- No expongas credenciales.
- Registra el prompt según AGENTS.md.
- Solicita autorización antes del commit.
- No ejecutes push ni merge.

## Resultado esperado

El registro de usuarios debe funcionar correctamente en el entorno autorizado. Informa la causa exacta del problema y la solución implementada.
```

## Causa y solución

El workspace carecía de `backend/.env` y de `APP_ENVIRONMENT` y `REGISTRATION_ENABLED` en el entorno del proceso. `Settings` aplicaba `APP_ENVIRONMENT=production` y `REGISTRATION_ENABLED=false`. Con estos valores, el router omitía `POST /api/v1/auth/register` y el frontend traducía cualquier HTTP 404 de la solicitud a «El registro no está habilitado en este entorno». El bloqueo predeterminado es intencional. Faltaba la habilitación explícita en el entorno local.

Se agregó `REGISTRATION_ENABLED=true` al `backend/.env` local ignorado por Git. En entornos deshabilitados, la API devuelve HTTP 403 con un mensaje específico, sin publicar la ruta en Swagger ni procesar los datos del alta. El cliente presenta el mensaje de la API y distingue el HTTP 404 de una ruta inexistente.

La instancia MySQL instalada en el equipo escucha en `3307`. Se ajustó `MYSQL_PORT` en el mismo archivo local. Con los valores predeterminados de autenticación, esa instancia devuelve MySQL `1045`. El backend necesita el usuario y la contraseña válidos del esquema autorizado para usar esa instancia. Las pruebas de escritura se ejecutaron en una base temporal.

Se aplicó un rango de 8 a 128 caracteres con una letra y un carácter especial (signo de puntuación o símbolo). Se mantienen Argon2id, la edad mínima y la unicidad del correo. El mínimo permite seguir usando contraseñas de más de ocho caracteres.

## Archivos afectados

- Backend: `backend/app/api/{auth,router}.py`, `backend/app/schemas/registration.py`, `backend/README.md` y `backend/tests/{test_account_management,test_authentication,test_registration}.py`.
- Frontend: `frontend/src/pages/CredentialsPage.jsx`, `frontend/src/auth/registrationPassword.js` y `frontend/tests/registration-password.test.js`.
- Configuración local fuera del control de versiones: `backend/.env`.

## Validaciones realizadas

- `python -m compileall app` y `python -m pytest` con el entorno virtual. Pasaron 73 pruebas.
- `pnpm.cmd lint`, `pnpm.cmd test` y `pnpm.cmd build` completaron correctamente. Pasaron las siete pruebas de frontend.
- La configuración local habilitó la ruta en Swagger. Las pruebas confirmaron `403` en el entorno bloqueado, `404` para una ruta ajena, y el alta autorizada con una contraseña de ocho caracteres y persistencia de su hash.
- El primer intento de prueba integral se detuvo por un tiempo de espera al arrancar Vite en desarrollo. Al servir la compilación del frontend, la prueba con Edge, FastAPI y MySQL 8.0 temporal verificó el rechazo de siete caracteres y de menores de edad, el alta con ocho caracteres, el hash Argon2id almacenado, el rechazo del correo duplicado y el inicio de sesión.
- `git diff --check` sin errores. `git check-ignore backend/.env` confirmó que la configuración local queda excluida.

## Resultado obtenido

La disponibilidad del registro queda controlada por la configuración de cada backend. El workspace local tiene activa la opción explícita.

## Aprobaciones y commits

- Se autorizó crear la rama local desde `main` mediante el permiso de la operación de Git.
- Pendiente de autorización: `fix(auth): corrige el registro en entornos autorizados`.

## Autorización de publicación

> Haz el commit de los archivos faltantes (usa git status) y realiza los push

Commit autorizado: "fix(auth): corrige el registro en entornos autorizados". Se autorizó publicar la rama.
