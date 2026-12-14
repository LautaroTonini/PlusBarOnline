# Almacenamiento de usuarios

- Fecha: 14-12-2026
- Rama de trabajo: `feat/user-model`

## Problema

PlusBar Online necesita persistir los datos de los usuarios para el futuro registro y la autenticación.

## Objetivo

Dejar disponible un esquema de usuarios y verificar que el backend pueda guardar y recuperar sus datos.

## Prompt original

```markdown
## Problema
```

## Seguimiento

```text
PlusBar Online necesita almacenar los datos de los usuarios para implementar posteriormente el registro y la autenticación.
```

## Solución implementada

La rama ya contenía una implementación local del modelo SQLAlchemy `User` y de la migración inicial de Alembic. Se verificó el trabajo existente. La tabla `users` guarda nombre, apellido, correo único, hash de contraseña, fecha de nacimiento, estado y marcas de tiempo.

## Archivos afectados

- Modelo y base declarativa: `backend/app/models/__init__.py`, `backend/app/models/user.py` y `backend/app/database.py`.
- Migraciones: `backend/alembic.ini`, `backend/migrations/env.py`, `backend/migrations/script.py.mako` y `backend/migrations/versions/94f5a62db39c_create_users.py`.
- Dependencias, pruebas y uso: `backend/requirements.txt`, `backend/requirements-dev.txt`, `backend/tests/test_user.py` y `backend/README.md`.
- Registro: `docs/prompts/history/14-12-2026-almacena-usuarios.md`.

## Validaciones realizadas

- `python -m compileall app` y `python -m pytest` desde `backend/` con el entorno virtual. Pasaron las ocho pruebas.
- En SQLite en memoria se aplicó la migración, se comprobó la coincidencia del esquema con los metadatos de SQLAlchemy, se revirtió la migración y se volvió a aplicar.
- `python -m alembic upgrade head --sql` generó el SQL para MySQL. La ejecución en MySQL quedó pendiente.
- `git diff --check` finalizó sin observaciones.

## Resultado obtenido

El almacenamiento de usuarios quedó verificado en SQLite. La aplicación de la migración a MySQL queda pendiente.

## Aprobaciones del desarrollador

El 14-12-2026, el desarrollador autorizó el commit propuesto con el mensaje «Realiza el commit».

## Commits realizados

`feat(backend): incorpora el almacenamiento de usuarios`
