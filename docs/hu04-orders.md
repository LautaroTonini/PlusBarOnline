# HU04 — Compras y entregas

El carrito pertenece a la cuenta autenticada y se conserva en la base de datos. Desde el catálogo, agregar un producto suma una unidad. Desde **Mi carrito** se puede fijar la cantidad o quitar el producto. La disponibilidad y los precios del carrito se actualizan al consultar la API. [Historia y criterios en Jira](https://lautarotonini-1786390720057.atlassian.net/browse/PO-9)

Al confirmar el pedido se elige el retiro en el local o el envío a una dirección propia vigente. El método de pago puede ser efectivo, transferencia bancaria o tarjeta. La confirmación conserva la selección con estado de pago pendiente. El flujo funciona sin procesador externo, datos de tarjeta ni cobro.

## API bajo `/api/v1`

Todas las operaciones requieren un token Bearer. Las rutas administrativas comprueban además el rol de la cuenta.

| Método y ruta | Operación |
| --- | --- |
| `GET /cart` | Devuelve productos, disponibilidad, subtotal, descuentos y total |
| `POST /cart/items` | Suma unidades con `product_id` y `quantity` |
| `PUT /cart/items/{product_id}` | Fija `quantity` |
| `DELETE /cart/items/{product_id}` | Quita el producto del carrito |
| `POST /orders` | Confirma un pedido con modalidad, dirección si corresponde, método de pago y clave de idempotencia |
| `GET /orders` | Lista pedidos propios mediante `offset` y `limit` |
| `GET /orders/{order_id}` | Devuelve el detalle de un pedido propio |
| `GET /admin/orders` | Lista pedidos para administración mediante `offset` y `limit` |
| `GET /admin/orders/{order_id}` | Devuelve el detalle y los próximos estados permitidos |
| `PATCH /admin/orders/{order_id}/status` | Actualiza `status` según la modalidad y el estado actual |

La confirmación acepta `delivery_method` con `shipping` o `pickup`, `payment_method` con `cash`, `bank_transfer` o `card` e `idempotency_key` como UUID. `address_id` se exige para envío y se omite o se envía como nulo para retiro. En caso de tiempo de espera, se conserva el UUID junto con la solicitud original. Repetir la confirmación con los mismos datos devuelve el mismo pedido. La fecha del pedido se emite en UTC con precisión de segundos desde la confirmación inicial, en concordancia con MySQL. Usar la misma clave con otra modalidad, dirección o forma de pago devuelve `409`.

El servidor valida la edad, disponibilidad y dirección. Los importes usan decimales, calculan el mejor descuento vigente y redondean cada unidad antes de sumar. El total corresponde a los productos. Los datos de los productos y la dirección quedan en el pedido como llegaron a la confirmación, por lo que los cambios futuros en catálogo o libreta de direcciones conservan el historial.

En MySQL, la confirmación usa el bloqueo de la cuenta para serializar los cambios de carrito y la clave de idempotencia. Adquiere después el bloqueo de la dirección cuando corresponde y de los productos por identificador. El pedido, sus partidas, el descuento de stock y el vaciado del carrito se guardan conjuntamente. El carrito admite hasta 100 productos distintos y 999 unidades por producto.

## Estados administrativos

| Estado actual | Siguientes estados |
| --- | --- |
| Pendiente | En preparación o cancelado |
| En preparación | Listo para retirar si es retiro, en camino si es envío, o cancelado |
| Listo para retirar o en camino | Entregado |
| Entregado o cancelado | Estado final |

La cancelación anterior al retiro o despacho repone las unidades una sola vez. Si una reposición desbordaría el stock máximo, la API devuelve `409` y conserva el pedido y el inventario hasta que se pueda ajustar el stock y reintentar.
