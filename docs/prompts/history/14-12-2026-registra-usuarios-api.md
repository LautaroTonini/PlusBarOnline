# Registro de usuarios mediante la API REST

- Fecha: 14-12-2026
- Rama de trabajo: `feat/user-registration`

## Problema

El backend dispone del modelo `User`, pero carece de una ruta REST para registrar usuarios.

## Objetivo

Registrar usuarios mediante la API y persistirlos en MySQL. Mantener la ruta deshabilitada en producción hasta incorporar la validación de mayoría de edad.

## Prompt original

```markdown
## Problema

PlusBar Online dispone de un modelo de usuario, pero todavía no permite registrar usuarios mediante la API REST.

## Objetivo

Implementar el registro de usuarios utilizando la arquitectura existente del backend.

## Instrucciones

- Comprueba que la rama actual sea feat/user-registration.
- Lee AGENTS.md.
- Analiza el modelo User y la conexión con MySQL.
- Crea los esquemas Pydantic de solicitud y respuesta.
- Implementa el repositorio de usuarios.
- Implementa el servicio de registro.
- Crea el endpoint POST /api/v1/auth/register.
- Valida los campos obligatorios.
- Normaliza y valida el correo electrónico.
- Comprueba que el correo electrónico no esté registrado.
- Valida la seguridad de la contraseña.
- Utiliza Argon2 para generar el hash de la contraseña.
- Implementa las pruebas correspondientes.
- Documenta el endpoint mediante Swagger.
- Ejecuta las validaciones correspondientes.

## Condiciones

- Respeta AGENTS.md.
- Reutiliza el modelo User existente.
- Mantén separadas las responsabilidades de cada módulo.
- No almacenes ni devuelvas contraseñas en texto plano.
- No incluyas password_hash en las respuestas de la API.
- Devuelve 409 si el correo electrónico ya está registrado.
- Devuelve 422 si los datos son inválidos.
- No implementes todavía el inicio de sesión ni JWT.
- No modifiques el frontend.
- No habilites el registro para producción hasta implementar la validación de mayoría de edad.
- Registra los prompts utilizados.
- Incluye el registro correspondiente en cada commit.
- Solicita autorización antes de realizar cada commit.
- No ejecutes push ni merge.

## Resultado esperado

Un endpoint de registro funcional que valide los datos, proteja las contraseñas y almacene los usuarios correctamente en MySQL, con pruebas automatizadas y commits atómicos.
```

## Solución implementada

Se avanzó `feat/user-registration` hasta la revisión local `356cad2` de `origin/main`, que ya contenía el modelo `User` y la migración `94f5a62db39c`. Se implementaron los esquemas Pydantic, el repositorio SQLAlchemy, el servicio de registro y `POST /api/v1/auth/register`. El servicio usa Argon2id y el repositorio maneja el conflicto de unicidad tanto en el flujo normal como ante inserciones concurrentes.

La ruta devuelve `201` con los datos públicos del usuario, `409` para correos duplicados y `422` para solicitudes inválidas. Las respuestas omiten la contraseña y su hash. Solo se publica en el entorno de desarrollo y se documenta en su Swagger.

## Archivos afectados

- API y configuración: `backend/app/api/auth.py`, `backend/app/api/router.py`, `backend/app/config.py`, `backend/app/main.py` y `backend/.env.example`.
- Persistencia y registro: `backend/app/database.py`, `backend/app/repositories/users.py`, `backend/app/schemas/registration.py` y `backend/app/services/registration.py`.
- Dependencias, documentación y pruebas: `backend/requirements.txt`, `backend/requirements-dev.txt`, `backend/README.md` y `backend/tests/test_registration.py`.
- Registro: `docs/prompts/history/14-12-2026-registra-usuarios-api.md`.

## Validaciones realizadas

- `python -m compileall app`, `python -m pip check` y `python -m pytest` con el entorno virtual del backend. Pasaron las 32 pruebas automatizadas.
- En una instancia temporal de MySQL 8.0 se aplicó la migración y se verificaron el alta, la persistencia, los hashes Argon2id, la validación de entradas y los conflictos de correo duplicado. Dos solicitudes concurrentes para el mismo correo devolvieron `201` y `409`.
- El primer intento de instalar Argon2 falló por la restricción de red del entorno aislado. La instalación se completó con el permiso específico para descargar las dependencias.
- `git diff --check` finalizó sin observaciones.

## Resultado obtenido

Registro disponible en desarrollo, documentado en Swagger y verificado en MySQL 8.0. Producción conserva el registro deshabilitado hasta implementar la validación de mayoría de edad.

## Aprobaciones del desarrollador

El 14-12-2026, el desarrollador pidió comprobar los archivos y realizar el commit si la revisión era satisfactoria.

```text
Comprueba los archivos para realiza el commit, en caso de error avisa
```

## Commits realizados

`feat(backend): agrega el registro de usuarios por api`
