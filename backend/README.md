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

Para configurar Gemini, consulta la [documentación de PlusTender](../docs/hu05-chatbot.md).
Con el entorno virtual activo, `python -m app.verify_gemini` comprueba el modelo
configurado en Google AI Studio.

## Migraciones y pruebas

Desde `backend/`, usa el entorno virtual para ejecutar `python -m app.seed`. El comando lee `backend/.env`, crea el esquema configurado con `utf8mb4` si hace falta, ejecuta Alembic hasta `head` y verifica el esquema resultante. En un esquema existente conserva los datos y su codificación. La cuenta MySQL necesita permiso `CREATE` para crear un esquema nuevo y permisos de migración sobre el esquema de la aplicación.

```powershell
.\.venv\Scripts\python.exe -m app.seed
```

Para cargar el catálogo de demostración en el esquema migrado, ejecuta
`.\.venv\Scripts\python.exe -m app.seed_products`. El seed carga productos y
promociones desde `data/products.json` y `data/promotions.json`; valida los JSON,
usa una transacción y omite registros ya gestionados para preservar cambios
administrativos. No reemplaza la inicialización de esquema con `app.seed`.

Desde `backend/`, aplica las migraciones al esquema MySQL configurado y consulta la revisión instalada.

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
```

La migración inicial crea `users` con un correo único por usuario. El modelo recibe el hash en `password_hash` y SQLAlchemy actualiza `updated_at` al modificar el registro. La revisión siguiente crea `addresses` con una clave foránea al usuario y conserva las filas existentes de `users`.

Las pruebas usan una base SQLite en memoria y aplican la migración antes de comprobar el modelo.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

## Funcionalidades de la API

Las rutas se agrupan bajo `/api/v1`. FastAPI publica el esquema OpenAPI en
`/openapi.json` y Swagger UI en `/docs` cuando el servicio está en ejecución.

- Autenticación, registro condicionado por entorno, perfil y direcciones de cuenta.
- Catálogo público en `GET /api/v1/products`, con búsqueda, filtros, precio final, promociones y disponibilidad.
- Administración protegida por rol de productos, inventario y promociones.
- Carrito persistente, confirmación idempotente, stock e historial privado de pedidos.
- PlusTender con Gemini opcional, lecturas acotadas del catálogo y respuestas locales de respaldo.

Guías por historia: [HU02 catálogo](../docs/hu02-catalog.md),
[HU03 administración](../docs/hu03-product-management.md),
[HU04 pedidos](../docs/hu04-orders.md) y
[HU05 PlusTender](../docs/hu05-chatbot.md). La [guía E2E](../docs/e2e.md)
describe el harness de pruebas MySQL aislado.

## Registro de usuarios en desarrollo

Aplica primero las migraciones. En el archivo `backend/.env` local, configurá `APP_ENVIRONMENT=development` o habilitá el registro explícitamente con `REGISTRATION_ENABLED=true`. Reiniciá el backend después de cambiar el entorno. Las variables del proceso tienen prioridad sobre el archivo local. En producción, habilitá `REGISTRATION_ENABLED=true` únicamente en el servicio autorizado. La variable está desactivada por defecto.

Abre [Swagger UI](http://127.0.0.1:8000/docs) y busca `POST /api/v1/auth/register` en **Autenticación**. Si el registro está deshabilitado, la ruta queda fuera de Swagger y devuelve `403` con el aviso del entorno. Un `404` señala una ruta inexistente en la API a la que se conectó el frontend.

La solicitud JSON requiere `first_name`, `last_name`, `email`, `password` y `birth_date` en formato `AAAA-MM-DD`. El correo se guarda en minúsculas y sin espacios exteriores. La contraseña admite entre 8 y 128 caracteres, con al menos una letra y un signo de puntuación o símbolo, como `!`, `#` o `@`. Los espacios no cuentan como caracteres especiales. La contraseña se almacena como un hash Argon2id.

El registro requiere 18 años cumplidos y acepta a quien cumple 18 el día de la solicitud. La API usa la fecha local del servidor y rechaza fechas de nacimiento futuras. Para una persona nacida el 29 de febrero, el cumpleaños se alcanza el 1 de marzo en años no bisiestos. La base guarda la fecha de nacimiento.

- `201 Created` devuelve el usuario creado y sus marcas de tiempo. La respuesta excluye la contraseña y su hash.
- `409 Conflict` indica que el correo ya está registrado.
- `422 Unprocessable Content` identifica los campos inválidos sin devolver los valores enviados. Para una fecha futura o una edad inferior a 18 años, identifica `birth_date` y explica el motivo del rechazo.

## Inicio de sesión y autenticación

Configura `JWT_SECRET_KEY` con una clave aleatoria de al menos 32 bytes, distinta para cada entorno. Deja la clave fuera del repositorio y configura `JWT_ACCESS_TOKEN_MINUTES` para ajustar la vigencia del token. El valor predeterminado es de 30 minutos. Si la clave está vacía, el login devuelve `503` y la comprobación de salud sigue disponible. Para generar una clave local, ejecuta este comando y guarda su resultado en `.env`.

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

1. Abre [Swagger UI](http://127.0.0.1:8000/docs) y envía `email` y `password` como JSON a `POST /api/v1/auth/login`. Una cuenta activa con credenciales válidas recibe `200` con `access_token`, `token_type` y `expires_in` en segundos.
2. Copia `access_token` en **Authorize** bajo **BearerAuth**, o envíalo en el encabezado `Authorization: Bearer <token>`.
3. Ejecuta `GET /api/v1/auth/me` para obtener el perfil de la cuenta activa. El backend vuelve a comprobar el estado de la cuenta en cada solicitud protegida.

El login devuelve el mismo `401` para correos inexistentes, contraseñas incorrectas y cuentas inactivas. `/me` devuelve `401` cuando falta el token, es inválido o expiró, o cuando la cuenta ya no está activa. Los JWT contienen solo el identificador interno del usuario, emisor, audiencia, emisión y vencimiento. Usa HTTPS al enviar credenciales y tokens fuera del entorno local. [Guía de autenticación de OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) · [Documentación de PyJWT](https://pyjwt.readthedocs.io/en/stable/api.html)

## Gestión de la cuenta

Autoriza las solicitudes con **BearerAuth** en Swagger. `PUT /api/v1/auth/me` recibe `first_name`, `last_name`, `email` y `birth_date`. El correo se normaliza y se comprueba su unicidad. Se vuelve a verificar la mayoría de edad antes de guardar. El esquema rechaza campos adicionales como `id` e `is_active`.

| Método | Ruta | Resultado |
| --- | --- | --- |
| `GET` | `/api/v1/users/me/addresses` | Lista las direcciones vigentes de la cuenta autenticada |
| `POST` | `/api/v1/users/me/addresses` | Agrega una dirección y devuelve `201` |
| `GET` | `/api/v1/users/me/addresses/{address_id}` | Consulta una dirección propia |
| `PUT` | `/api/v1/users/me/addresses/{address_id}` | Actualiza una dirección propia |
| `DELETE` | `/api/v1/users/me/addresses/{address_id}` | Marca la dirección como eliminada y devuelve `204` |

Los formularios de dirección requieren `label`, `street`, `number`, `city`, `province`, `postal_code` y `country`. `unit` es opcional. La API determina el titular a partir de la sesión y devuelve `404` para direcciones ajenas o dadas de baja. La baja conserva internamente la fila.
