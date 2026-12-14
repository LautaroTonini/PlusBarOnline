# Inicio de sesión y autenticación mediante JWT

- Fecha: 14-12-2026
- Rama de trabajo: `feat/user-login`

## Problema

El backend registra usuarios y valida su mayoría de edad, pero carece de inicio de sesión y autenticación de solicitudes.

## Objetivo

Emitir credenciales JWT para usuarios activos registrados en MySQL y habilitar el acceso autenticado al perfil.

## Prompt original

```markdown
## Problema

PlusBar Online permite registrar usuarios y validar su mayoría de edad, pero todavía no dispone de un sistema de inicio de sesión y autenticación.

## Objetivo

Implementar un sistema de autenticación seguro mediante JWT, utilizando los usuarios registrados en MySQL.

## Instrucciones

- Comprueba que la rama actual sea feat/user-login.
- Lee AGENTS.md.
- Analiza la arquitectura existente del backend.
- Reutiliza el modelo y el repositorio de usuarios.
- Crea los esquemas Pydantic necesarios para la autenticación.
- Implementa el servicio de inicio de sesión.
- Crea el endpoint POST /api/v1/auth/login.
- Comprueba que el usuario esté registrado y activo.
- Verifica la contraseña utilizando Argon2.
- Genera un token JWT con tiempo de expiración.
- Configura la clave secreta y el tiempo de expiración mediante variables de entorno.
- Actualiza .env.example sin incluir credenciales reales.
- Implementa una dependencia reutilizable para autenticar usuarios mediante JWT.
- Crea el endpoint protegido GET /api/v1/auth/me para obtener los datos del usuario autenticado.
- Implementa las pruebas correspondientes.
- Documenta la autenticación mediante Swagger.
- Ejecuta las validaciones correspondientes.

## Condiciones

- Respeta AGENTS.md.
- Reutiliza la arquitectura y los servicios existentes.
- No almacenes claves secretas en el código fuente.
- No incluyas información sensible dentro del token JWT.
- No devuelvas contraseñas ni hashes en las respuestas.
- Devuelve HTTP 401 ante credenciales incorrectas, tokens inválidos o expirados.
- Utiliza el mismo mensaje de error para correos inexistentes y contraseñas incorrectas.
- No permitas el acceso a usuarios inactivos.
- No modifiques el frontend.
- No implementes todavía la recuperación de contraseñas ni refresh tokens.
- Registra los prompts utilizados.
- Incluye el registro correspondiente en cada commit.
- Solicita autorización antes de realizar cada commit.
- No ejecutes push ni merge.

## Resultado esperado

Un sistema de autenticación funcional y seguro que permita iniciar sesión, generar tokens JWT y acceder a recursos protegidos, con pruebas automatizadas y cambios organizados en commits atómicos.
```

## Solución implementada

Se verificó que `feat/user-login` ya contenía el código de registro y control de edad presente en la referencia local de `origin/main`. El login reutiliza el modelo `User`, el repositorio SQLAlchemy, la normalización de correo y Argon2. Los correos inexistentes, las contraseñas incorrectas y las cuentas inactivas comparten una respuesta `401`.

Los tokens HS256 incluyen `sub`, `iss`, `aud`, `iat` y `exp`. La dependencia Bearer verifica el token y comprueba que la cuenta siga activa. `JWT_SECRET_KEY` se configura por entorno, y `JWT_ACCESS_TOKEN_MINUTES` controla la vigencia, con un valor predeterminado de 30 minutos. Con la clave vacía, la autenticación devuelve `503` cuando necesita firmar o verificar un token. Swagger documenta el login y el esquema Bearer del perfil.

## Archivos afectados

- API: `backend/app/api/auth.py`, `backend/app/api/dependencies.py`, `backend/app/api/router.py` y `backend/app/main.py`.
- Configuración y dependencias: `backend/app/config.py`, `backend/.env.example` y `backend/requirements.txt`.
- Persistencia y esquemas: `backend/app/repositories/users.py`, `backend/app/schemas/authentication.py`, `backend/app/schemas/users.py` y `backend/app/schemas/registration.py`.
- Servicios: `backend/app/services/authentication.py`, `backend/app/services/passwords.py`, `backend/app/services/registration.py` y `backend/app/services/tokens.py`.
- Pruebas y documentación: `backend/tests/conftest.py`, `backend/tests/test_authentication.py`, `backend/tests/test_registration.py` y `backend/README.md`.
- Registro: `docs/prompts/history/14-12-2026-autentica-usuarios-con-jwt.md`.

## Validaciones realizadas

- `python -m compileall app`, `python -m pip check` y `python -m pytest` con el entorno virtual del backend. Pasaron las 56 pruebas.
- Las pruebas cubren el login con una cuenta registrada, la vigencia configurable, el perfil, el manejo uniforme de credenciales rechazadas, tokens vencidos o inválidos, la desactivación de cuentas, Swagger y CORS.
- En una instancia temporal de MySQL 8.0 se verificaron el registro, la comprobación de la contraseña con Argon2, el acceso al perfil con JWT y el rechazo del token y del login después de desactivar la cuenta.
- `git diff --check` finalizó sin observaciones.

## Resultado obtenido

El backend puede autenticar una cuenta activa, emitir un JWT y devolver el perfil mediante una solicitud Bearer.

## Aprobaciones del desarrollador

El 14-12-2026, el desarrollador autorizó el commit propuesto con la respuesta «Si».

## Commits realizados

`feat(backend): agrega inicio de sesión y autenticación jwt`
