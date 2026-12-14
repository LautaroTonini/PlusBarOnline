# HU02 · Catálogo público

La página `/catalogo` permite consultar productos activos sin iniciar sesión. Muestra el nombre, la imagen registrada, el precio en pesos argentinos y la disponibilidad. Los productos agotados siguen visibles con la indicación «Sin stock». [Criterios HU02 en Jira](https://lautarotonini-1786390720057.atlassian.net/browse/PO-7)

## API

| Endpoint | Uso |
| --- | --- |
| `GET /api/v1/products` | Catálogo paginado. Acepta `q`, `category`, `brand`, `min_price`, `max_price`, `sort` (`price_asc` o `price_desc`), `limit` y `offset`. |
| `GET /api/v1/products/filters` | Categorías y marcas distintas del catálogo activo. |

La búsqueda por nombre acepta coincidencias parciales y trata literalmente los caracteres especiales. Los límites de precio son inclusivos y se aplican al precio final. La respuesta contiene `items`, `total`, `limit` y `offset`. Cada producto incluye `price`, `final_price`, `discount_percent`, `available` y su información pública. Los importes viajan como cadenas decimales. Ambos endpoints están documentados en Swagger bajo «Catálogo».

## Productos, inventario y promociones

La revisión Alembic `c20400000002` agrega las tablas `products` y `promotions`. La base restringe el stock y el precio a valores no negativos, los descuentos a enteros de 1 a 100 y la fecha de fin a un instante posterior al de inicio.

Cada promoción se asocia a un producto. Su vigencia comienza en el instante de inicio y termina justo antes del instante de fin. Se usa UTC y gana el mayor descuento si coinciden varias promociones. El precio final se redondea a dos decimales. Administración, catálogo y compras comparten esta definición. La migración preserva los datos del catálogo y bloquea una reversión que los eliminaría.
