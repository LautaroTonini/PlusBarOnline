# Backend de PlusBar Online

Desde `backend/`, instala las dependencias en el entorno virtual y copia el archivo de ejemplo.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Para conectar MySQL, crea el esquema y un usuario con acceso a ese esquema. Completa los campos `MYSQL_*` en `backend/.env` con los datos de esa instancia. Las variables de entorno tienen prioridad sobre el archivo local.

- [Estado del proceso](http://127.0.0.1:8000/api/health) devuelve `200` aunque MySQL esté apagado.
- [Estado de MySQL](http://127.0.0.1:8000/api/v1/health) ejecuta `SELECT 1` y devuelve `200` si obtiene conexión o `503` si la base no está disponible.
- [Documentación interactiva](http://127.0.0.1:8000/docs) describe las rutas de la API.

Para servir el frontend desde otro origen, ajusta `CORS_ORIGINS` con una lista JSON de los orígenes exactos permitidos, con esquema y puerto cuando corresponda.

## Migraciones y pruebas

Desde `backend/`, aplica las migraciones al esquema MySQL configurado y consulta la revisión instalada.

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
```

La migración inicial crea `users` con un correo único por usuario. El modelo recibe el hash en `password_hash` y SQLAlchemy actualiza `updated_at` al modificar el registro.

Las pruebas usan una base SQLite en memoria y aplican la migración antes de comprobar el modelo.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

## Registro de usuarios en desarrollo

Aplica primero la migración de `users`. En el archivo `.env` local, configura `APP_ENVIRONMENT=development` y reinicia el servidor. Abre [Swagger UI](http://127.0.0.1:8000/docs) y busca `POST /api/v1/auth/register` en **Autenticación**. La configuración predeterminada `APP_ENVIRONMENT=production` mantiene deshabilitada la ruta de registro.

La solicitud JSON requiere `first_name`, `last_name`, `email`, `password` y `birth_date` en formato `AAAA-MM-DD`. El correo se guarda en minúsculas y sin espacios exteriores. La contraseña debe tener entre 15 y 128 caracteres y se almacena como un hash Argon2id. Las frases con espacios son válidas.

El registro requiere 18 años cumplidos y acepta a quien cumple 18 el día de la solicitud. La API usa la fecha local del servidor y rechaza fechas de nacimiento futuras. Para una persona nacida el 29 de febrero, el cumpleaños se alcanza el 1 de marzo en años no bisiestos. La base guarda la fecha de nacimiento.

- `201 Created` devuelve el usuario creado y sus marcas de tiempo. La respuesta excluye la contraseña y su hash.
- `409 Conflict` indica que el correo ya está registrado.
- `422 Unprocessable Content` identifica los campos inválidos sin devolver los valores enviados. Para una fecha futura o una edad inferior a 18 años, identifica `birth_date` y explica el motivo del rechazo.
