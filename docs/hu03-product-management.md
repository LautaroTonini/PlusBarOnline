# HU03 · Gestión de productos, stock y promociones

El panel está en `/admin/productos`. Las cuentas administradoras pueden listar productos activos e inactivos, registrar productos, editar sus datos, ajustar inventario y gestionar promociones con vigencia. Los criterios de aceptación corresponden a la historia y sus subtareas. [HU03 en Jira](https://lautarotonini-1786390720057.atlassian.net/browse/PO-8)

## Acceso administrativo

Aplicá las migraciones con `python -m alembic upgrade head` desde `backend` y usá una cuenta activa previamente registrada. Un operador con acceso al servidor y a la base de datos puede conceder o revocar el rol mediante el entorno virtual del backend.

```powershell
python -m app.admin_role grant correo@example.com
python -m app.admin_role revoke correo@example.com
```

Las cuentas existentes y las nuevas comienzan con el rol desactivado. El servidor vuelve a consultar el rol en cada solicitud autenticada. Después de una concesión, el usuario puede volver a iniciar sesión para que el navegador actualice la navegación. Una revocación bloquea las operaciones administrativas de inmediato. [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## API administrativa

La documentación interactiva está en `/docs`, bajo **Administración de productos**. Los endpoints requieren un JWT autenticado con rol administrador.

| Método | Ruta relativa a `/api/v1/admin/products` | Operación |
|---|---|---|
| GET | raíz | Lista paginada con `limit` y `offset`, incluye inactivos |
| POST | raíz | Alta con datos, clasificación alcohólica explícita y stock inicial |
| PUT | `/{product_id}` | Edita nombre, descripción, tipo, categoría, marca, imagen y precio |
| PUT | `/{product_id}/status` | Establece el estado en activo o inactivo con `is_active` |
| POST | `/{product_id}/stock-adjustments` | Aplica un ajuste entero `delta` |
| GET | `/{product_id}/promotions` | Consulta promociones con `limit` y `offset` |
| POST | `/{product_id}/promotions` | Registra `discount_percent`, `starts_at` y `ends_at` |
| PUT | `/{product_id}/promotions/{promotion_id}` | Modifica el descuento y la vigencia de una promoción del producto |

Una URL de imagen `http` o `https` representa una imagen hospedada. El inventario se ajusta con un incremento o una reducción sobre las unidades actuales. La actualización de la ficha comercial conserva el stock actual y el servidor rechaza con `409` un movimiento que produciría un valor negativo o fuera del rango de la columna. Una imagen se deja vacía para retirar el enlace existente.

El descuento es un porcentaje entero de 1 a 100. Las fechas de vigencia se envían con zona horaria y se guardan como UTC con precisión de segundos. El fin debe ser posterior al inicio. El catálogo aplica la promoción desde el inicio inclusive hasta el fin exclusivo y utiliza el mayor descuento cuando coinciden varias promociones vigentes.

En **Promociones**, el botón **Editar promoción** abre los datos guardados de la
promoción seleccionada. Al guardar, el catálogo refleja el nuevo descuento y su
período. La API devuelve `404` si la promoción indicada pertenece a otro producto.
