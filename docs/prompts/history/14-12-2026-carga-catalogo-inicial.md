# Carga inicial del catálogo de productos

- Fecha: 14-12-2026
- Rama: `feat/catalog-seed`
- Problema: el esquema de MySQL se puede inicializar, pero el catálogo queda vacío.
- Objetivo: sembrar productos y promociones de demostración para probar el flujo comercial.

## Prompt original del desarrollador

```text
Implementa un seed de productos para PlusBar Online.

Se necesita un seed para inicializar la base de datos con productos

**Objetivo**

Poblar la base de datos MySQL con un catálogo inicial de productos para permitir el uso y las pruebas de todas las funcionalidades comerciales de PlusBar.

**Preparación**

- Lee AGENTS.md.
- Revisa los modelos, repositorios, servicios, migraciones y esquemas actuales de productos y promociones.
- Crea la rama feat/catalog-seed desde main actualizado.
- Utiliza subagentes para trabajar en paralelo en la generación del catálogo, la implementación del seed y las pruebas.

**Catálogo**

Genera 120 productos utilizando nombres y marcas comerciales reales disponibles habitualmente en Argentina, con precios y stock de demostración:

- 20 cervezas.
- 20 vinos.
- 15 whiskies.
- 10 vodkas.
- 10 gins.
- 10 rones.
- 10 fernets y aperitivos.
- 5 tequilas.
- 5 licores.
- 15 bebidas sin alcohol.

Cada producto debe incluir todos los atributos compatibles con el modelo existente, incluyendo nombre, marca, categoría, descripción, precio en ARS, stock, imagen y estado.

Incluye distintas presentaciones y tamaños cuando corresponda.

Utiliza imágenes válidas y legalmente reutilizables. Si no hay imágenes disponibles, utiliza un placeholder local por categoría. No inventes URLs.

Los precios deben ser datos de demostración, no precios comerciales verificados.

**Implementación**

- Crea backend/data/products.json.
- Crea backend/data/promotions.json.
- Crea backend/app/seed_products.py.
- Reutiliza la configuración de MySQL, SQLAlchemy y los modelos existentes.
- Mantén separado el seed de productos del seed de inicialización de la base de datos.
- No crees tablas manualmente: utiliza las migraciones existentes.
- Implementa un seed idempotente que pueda ejecutarse varias veces sin duplicar productos ni promociones.
- No sobrescribas precios, stock o información modificada posteriormente por un administrador.
- No elimines datos existentes.
- Utiliza transacciones y rollback ante errores.
- Valida los archivos JSON antes de insertar los datos.
- Muestra un resumen de productos insertados, omitidos y errores.

**Promociones y estados**

- Incluye 20 productos con promociones vigentes.
- Incluye promociones vencidas y futuras para comprobar su filtrado.
- Incluye 10 productos sin stock.
- Incluye 5 productos desactivados.
- Garantiza que el stock nunca sea negativo.
- Utiliza fechas relativas a la ejecución inicial para las promociones.

**Pruebas**

Comprueba:

- Inserción correcta de productos.
- Inserción correcta de promociones.
- Conservación de productos existentes.
- Conservación del stock modificado.
- Compatibilidad con MySQL.
- Visualización en el catálogo del frontend.
- Búsquedas y filtros.
- Ordenamiento por precio.
- Visibilidad de promociones.
- Disponibilidad de stock.
- Compatibilidad con el carrito y PlusTender.

Ejecuta las pruebas existentes del backend y frontend, además de las nuevas pruebas.

**Documentación**

Actualiza el README con las instrucciones para ejecutar:

python -m app.seed

python -m app.seed_products

Registra los prompts realmente utilizados por el agente principal y los subagentes según AGENTS.md.

Realiza commits atómicos siguiendo Conventional Commits y solicita autorización antes de cada commit.

No realices push ni merge sin autorización.

Al finalizar, presenta un resumen de los archivos creados, cantidad de productos, promociones, pruebas ejecutadas y resultados.
```

## Seguimiento del desarrollador

```text
Traceback (most recent call last):
  File "C:\Users\norma\OneDrive\Documentos\python2\PlusBar\backend\app\seed_products.py", line 15, in <module>
    from .database import engine
ImportError: attempted relative import with no known parent package
```

```text
La inicializacion de base de datos con seed y seed_products funciona bien, muedes hacer el commit
```

## Prompts del agente principal a los subagentes

### Catálogo

```text
Genera backend/data/products.json y placeholders locales originales por categoría bajo frontend/public, siguiendo los requisitos del usuario. Usa formato canónico de Product model (name, description, image_url, category, brand, price, stock, is_active, is_alcoholic), sin ID; coordina tus nombres con seed y pruebas por mensaje. Usa el fallback local solicitado. Verifica nombres/presentaciones comerciales con fuentes cuando sea necesario. No edites otros archivos, no prepares ni hagas commits. Reporta archivos, validaciones, fuentes y decisiones.

Cuando termines, comparte las consultas o prompts relevantes y los mensajes de coordinación que enviaste a otros subagentes, para registrar las instrucciones efectivamente usadas, además de las fuentes que respaldan las presentaciones.
```

### Implementación

```text
Implementa backend/app/seed_products.py y backend/data/promotions.json conforme al usuario. Revisa modelos/repositorios y migra únicamente si identificas necesidad, consultándome antes de editar cualquier otro archivo. Prioriza idempotencia incluso tras edición administrativa, fechas iniciales, transacción/rollback y concurrencia MySQL; usa espacios de identidad reservados o estrategia durable que no reemplace existentes, coordinando conmigo decisiones. Coordina formato con catalogo y API con pruebas. No prepares Git ni hagas commits. Reporta decisiones y validaciones.

Implementa una migración Alembic aditiva (y metadata) mínima para una marca durable de ejecución inicial por nombre/versión del catálogo, con fecha UTC. Como el catálogo es fijo y la carga atómica, una marca única basta para que reruns omitan todo sin depender de nombres editables ni IDs reservados. En primera ejecución conserva coincidencias de producto por identidad natural, y considera qué hacer con promociones manuales ya existentes, sin sobreescribirlas. Usa las migraciones del proyecto para toda DDL, serializa dos ejecuciones MySQL y coordina pruebas. Documentaré que futuras ampliaciones del conjunto requerirían una nueva versión o estrategia.

Yo edito ProductData/frontend para permitir rutas locales estrictas. Reutiliza desde app.schemas.product_admin el alias ProductImageUrl que será HttpUrl | Annotated[str, StringConstraints(pattern=r'^/catalog-placeholders/[a-z0-9-]+\.png$', max_length=2048)] y el ProductCreate (con su validación de HttpUrl).

El alias ProductImageUrl ya está implementado y ProductData acepta rutas locales. MySQL 8.0.44 de pruebas está iniciado en 127.0.0.1:33317; ejecutaré el smoke real. Avísame tus resultados e instrucciones adicionales al subagente catalogo/pruebas tal como las enviaste para el registro.
```

### Pruebas

```text
Implementa nuevas pruebas backend y frontend que cubran los casos del usuario usando test fixtures aislados y los datos sembrados cuando corresponda. Revisa cómo ejecutar suites, coordina con seed y catalogo formatos y casos, y ejecuta tus pruebas cuando los archivos estén disponibles. No edites código productivo ni prepares Git ni commits. Reporta cobertura y limitaciones. Yo me encargo de intentar el entorno MySQL real y verificación visual.

Voy a permitir la ruta estricta de placeholder en ProductData y el input admin. Agrega, si es natural en tu flujo, una verificación API de que se pueda guardar un producto sembrado conservando la imagen local. MySQL 8.0.44 local está accesible, intentaré comprobar la carga desde CLI en esquema aislado y el frontend en Edge.

No encontré referencias a PlusTender en los archivos versionados. Si no implica mucho, verifica también que el asistente actual /api/v1/chat/messages pueda recomendar un producto sembrado; así se cubre su catálogo junto con el carrito, e informaré que el nombre PlusTender no aparece en el repositorio.

Al terminar, comparte para el registro los mensajes con instrucciones o pedidos de coordinación que enviaste a otros subagentes, tal como los escribiste.
```

## Prompts de coordinación entre subagentes

De pruebas a implementación y catálogo, respectivamente.

```text
Necesito tu contrato público de funciones y estructura de JSON para escribir pruebas sin esperar al archivo. Usaré api_engine (SQLite migrada), integración pública catálogo/carrito/PlusTender y validación/rollback/administración.

¿Cuáles serán tus categorías literales y un producto representativo disponible/sin alcohol? Para pruebas usaré datos cargados, e invariantes fijos de cantidades por categoría.
```

De implementación a pruebas.

```text
API propuesta: load_seed_data(data_dir: Path = DATA_DIR) -> SeedData valida Pydantic; seed_catalog(db_engine: Engine = engine, *, data_dir: Path = DATA_DIR, at: datetime | None = None) -> SeedSummary con products_inserted/products_skipped/promotions_inserted/promotions_skipped; lanza validación/SQLAlchemy ante error. Promociones JSON lista {product_name, discount_percent, starts_in_days, ends_in_days}; discuto con el principal cómo preservar identidad frente a cambios de nombre sin tablas manuales. Usa por ahora la API indicada.

Confirmado seed durable con migración aditiva tabla catalog_seed_runs. Tras primer commit, reruns validan JSON igualmente y devuelven todo como omitido, sin insertar ni recalcular. Se preserva producto preexistente cuyo name+brand+category coincide (sin importar mayúsculas/acento); sus promociones vigentes/manuales potencialmente coincidentes se preservarán. Tests separados deben usar base aislada/migrada; seed_catalog mantiene contrato anunciado.

Ya están seed_products.py, migration f50400000005 y promotions.json (20 vigentes, 2 vencidas, 2 futuras). Coincidencias preexistentes se conservan por (nombre, marca, categoría) ignorando mayúsculas/acento. Si tienen una promo que solapa la del seed, se omite la promocional. El ProductImageUrl compartido del que depende seed_products.py lo está incorporando el principal.

Si todavía estás editando el test, extiende test_seed_preserves_existing_products_and_subsequent_admin_edits para que el producto preexistente tenga una promoción manual vigente y comprueba que se conserva como única de ese producto y el resumen refleja una promoción omitida. Si ya cerraste, avísame y lo dejo para smoke.
```

De implementación a catálogo.

```text
Valido atributos del modelo y cargaré 20 promociones vigentes más una futura y una vencida por cada par que acordemos. Envíame cuanto antes nombres concretos de 24 productos elegibles activos con stock (ideal 2–3 por categoría), ruta exacta para placeholders y confirma JSON formato lista con name, description, image_url, category, brand, price, stock, is_active, is_alcoholic. El enlace de promociones será el nombre exacto.
```

## Consultas comerciales del subagente de catálogo

```text
Argentina supermercado Carrefour cervezas Quilmes 473 Patagonia 473 Andes Origen 473 Imperial 473 Heineken Corona 330 Stella Artois 330 Budweiser 473
Argentina supermercado Coto bebidas vinos malbec 750 Trapiche Alamos Norton Santa Julia Finca Las Moras Cafayate Callia Los Haroldos
Argentina whisky gin vodka ron tequila licores Carrefour Jumbo Argentina 700 750 bebidas Absolut Smirnoff Havana Club Gordon's Tanqueray
Argentina aperitivos Fernet Branca 750 450 1882 Cinzano Campari Gancia Aperol Martini Cynar licores Argentina Jumbo
comprar whisky Argentina vinoteca Johnnie Walker Red Label Black Double Black Chivas Ballantines Jameson Jack Daniels 700 750 sitio whisky
comprar gin vodka Argentina vinoteca Beefeater Bombay Sapphire Heráclito Príncipe Apóstoles Bulldog 700 750 Sernova Skyy Absolut
comprar ron argentina Bacardi Captain Morgan Havana Club 3 Especial 7 Flor de Caña Malibu tequila Jose Cuervo Olmeca 750
Argentina comprar licor Baileys Amarula Kahlua Cointreau Tia Maria licor 700 750 vinoteca
site:carrefour.com.ar bebidas agua soda Coca Cola Pepsi Sprite Schweppes Pomelo Paso de los Toros Baggio Cepita
site:carrefour.com.ar smirnoff 700 vodka absolut 750 Skyy vodka Sernova 700
Argentina tequila Jose Cuervo Especial Silver Reposado 750 Olmeca Altos Plata 700 Don Julio 750 tequila Argentina tienda
site:carrefour.com.ar cervezas quilmes stella andes imperial patagonia lata 473
site:carrefour.com.ar vino alamos malbec santa julia chardonnay trapiche malbec vino 750
Argentina distribuidora gaseosas Coca Cola sin azucar 1.5 Sprite Fanta Pepsi Seven Up agua Villavicencio Eco de los Andes 1.5 Levite Baggio Speed Red Bull
"Smirnoff" "700" "No 21" Argentina vodka Green Apple Raspberry 700
Argentina comprar vodka Absolut Mango Citron Raspberri Vanilia botella 750 Skyy 750 Sernova 700 catálogo vodka
Argentina catálogo gin "Heráclito" "700" "Tanqueray" "750" Gordon's 700
"White Horse" "750" Argentina "Dewar" whisky 750 "Famous Grouse" 700
"Captain Morgan" "750" Argentina "Original Spiced Gold"
"Callia Alta" "Shiraz" "750" "Toro" "Clásico" vino tinto litro Argentina
"Heráclito" "London Dry" "700" argentina gin
"Callia Alta Shiraz" "750" Argentina vino
"Toro Clásico Tinto" "1" Argentina vino envase
"The Famous Grouse" whisky 700 ml Argentina tienda
"Santa Julia" "Chenin Dulce Natural" Argentina 750
"Callia Alta" Shiraz vino Callia 750
vino Toro clásico tinto 1 litro tetra Argentina Toro
"Tanqueray London Dry" "750" gin Argentina 750
"White Horse" "750" whisky Argentina supermercado
"Quilmes Clásica" "1 L" botella Argentina
```

Las consultas respaldaron nombres y presentaciones, y los importes se definieron
como valores de demostración. [Carrefour Maxi](https://comerciante.carrefour.com.ar/search/cerveza-blanca-oro-andes-origen-lata-x-473-cc) · [RAVSA](https://www.ravsa.com.ar/Catalogo_Productos_RAVSA_2023.pdf#page=5) · [Espacio Vino](https://www.espaciovino.com.ar/vinos-ficha/Santa-Julia-Chenin-Dulce-Natural) · [Atlántica Distribución](https://atlanticadistribucion.com/api/precios#page=21) · [Almacén de Bebidas](https://almacendebebidas.com.ar/whisky/) · [TMT Vodka](https://tmtmarket.com.ar/bebidas/destilados/vodka/) · [Drinkshop](https://www.drinkshop.com.ar/gin-catalogo) · [TMT Ron](https://tmtmarket.com.ar/bebidas/destilados/ron/) · [Supertop](https://www.supertop.com.ar/bebidas/fernet-y-aperitivos) · [Bebiendo Estrellas](https://www.bebiendoestrellas.com.ar/espirituosas/tequilas/) · [Día](https://diaonline.supermercadosdia.com.ar/bebidas/aperitivos-y-destilados/licores-y-cremas) · [El Lagar](https://www.ellagarwineshop.com.ar/licores/) · [DF Bebidas](https://dfbebidas.com.ar/bebidas-s-alcohol/).

## Solución y archivos afectados

- `backend/data/products.json` y `backend/data/promotions.json` definen 120 productos, 10 sin stock, 5 desactivados y 24 promociones relativas a la primera carga.
- `backend/app/seed_products.py` valida ambos archivos y registra la primera ejecución exitosa en la misma transacción que las inserciones. La tabla se define en `backend/app/models/catalog.py` y se crea con `backend/migrations/versions/f50400000005_create_catalog_seed_runs.py`.
- `frontend/public/catalog-placeholders/` contiene diez PNG originales. `backend/app/schemas/product_admin.py` y `frontend/src/components/ProductAdminEditor.jsx` admiten sus rutas locales en las ediciones.
- `backend/tests/test_seed_products.py` y `frontend/tests/seeded-catalog.test.js` cubren la carga y el uso del catálogo. `README.md` y `backend/README.md` documentan la ejecución.

## Validaciones y resultados

- La rama existente y la referencia remota de `main` coincidían en `2a0991c`.
- MySQL 8.0.44 en una instancia aislada aplicó las migraciones desde cero. La primera carga insertó 120 productos y 24 promociones (20 vigentes, 2 vencidas y 2 futuras). La segunda omitió 120 productos y 24 promociones. Dos cargas concurrentes produjeron una sola inserción del catálogo. Se conservó el nombre, el stock y el precio editados antes de una nueva ejecución.
- Edge cargó el catálogo con 115 productos activos y comprobó la imagen local, búsqueda, categoría, orden por precio, vigencia de promociones y presentación de productos agotados. La API sobre MySQL aplicó el descuento en el carrito y el pedido, y el asistente recuperó un producto del catálogo. La búsqueda en los archivos versionados no localizó una integración con el nombre PlusTender.
- `python -m compileall app` y las 6 pruebas nuevas del backend pasaron. El 14-12-2026, la suite completa dio 99 aprobadas, 1 fallo y 3 errores de preparación en `test_commerce_flow.py` y `test_product_admin.py`. Sus contraseñas aleatorias pueden carecer del símbolo requerido y el alta devuelve 422. Los cuatro casos pasaron al volver a ejecutarlos con `python -m pytest -q --lf --tb=no` en seis reintentos. Las 103 pruebas pasaron entre la ejecución completa y los reintentos.
- Las 12 pruebas del frontend, `pnpm lint` y `pnpm build` pasaron.

## Aprobaciones y commits

- El desarrollador confirmó la ejecución exitosa de ambos módulos y autorizó el commit el 14-12-2026.
- Mensaje aprobado para esta tarea: `feat(catalogo): incorpora el catálogo inicial de demostración`.
