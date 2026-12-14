# Implementación coordinada de HU02 a HU05

- Fecha: 14-12-2026
- Rama de integración: `test/integration`
- Base: `origin/main` en `a29c164`, con HU01 incluida.

## Problema y objetivo

Completar catálogo, administración de inventario y promociones, compras y entregas, y asistente. El trabajo se divide en worktrees y se verifica en una copia de integración local.

## Prompt original

```markdown
# Problema

PlusBar Online necesita completar todas las historias de usuario pendientes para finalizar el desarrollo de la aplicación web.

# Objetivo

Implementar las historias de usuario HU02, HU03, HU04 y HU05 utilizando múltiples subagentes especializados, trabajando en paralelo siempre que las dependencias técnicas lo permitan.

Actúa como agente coordinador. Delega la implementación en subagentes reales, supervisa sus resultados y garantiza la integración del sistema.

# 1. Análisis inicial

- Lee AGENTS.md y todas las instrucciones del repositorio.
- Analiza el estado actual del proyecto, las ramas y los commits.
- Consulta la documentación de las historias de usuario y los diagramas UML.
- Verifica el estado de la HU01.
- Identifica funcionalidades existentes para evitar duplicaciones.
- Define los contratos de API, modelos compartidos y dependencias entre historias.
- Asigna a cada subagente un Git worktree independiente y una rama específica.
- Registra el prompt maestro y los prompts delegados según las convenciones existentes.

# 2. Subagente 1 — HU02: Consulta del catálogo de productos

Rama: feat/hu02-catalog

Implementar frontend, backend, documentación y pruebas para:

- Catálogo accesible sin iniciar sesión.
- Modelo de productos coherente con el diagrama de clases.
- Visualización de nombre, imagen, precio y disponibilidad.
- Búsqueda por nombre.
- Filtros por categoría, marca y rango de precios.
- Ordenamiento ascendente y descendente por precio.
- Visualización de promociones activas.
- Estados de carga, error y resultados vacíos.
- Diseño responsive.
- Endpoints documentados mediante Swagger.

Coordinar con el subagente de HU03 para compartir el modelo de productos y promociones sin duplicarlo.

# 3. Subagente 2 — HU03: Gestión de productos, stock y promociones

Rama: feat/hu03-product-management

Implementar frontend, backend, documentación y pruebas para:

- Autenticación y autorización administrativa.
- Panel de administración.
- Listado de productos.
- Registro de nuevos productos.
- Modificación de datos, imágenes y precios.
- Activación y desactivación de productos.
- Gestión de inventario.
- Validación de cantidades no negativas.
- Creación de promociones con descuentos y períodos de vigencia.
- Validación de descuentos y fechas.
- Restricción de operaciones administrativas para clientes.
- Actualización de la información visible en el catálogo.

Reutilizar los modelos compartidos acordados con el subagente de HU02.

# 4. Subagente 3 — HU04: Gestión de compras y entregas

Rama: feat/hu04-orders

Iniciar la implementación dependiente del catálogo cuando los modelos y contratos correspondientes estén disponibles.

Implementar frontend, backend, documentación y pruebas para:

- Carrito de compras asociado al cliente.
- Incorporación y eliminación de productos.
- Modificación de cantidades.
- Cálculo de subtotales, descuentos y total.
- Verificación de disponibilidad.
- Selección de envío a domicilio o retiro en el local.
- Selección de una dirección perteneciente al usuario.
- Selección del método de pago.
- Confirmación de pedidos.
- Descuento de stock mediante transacciones.
- Prevención de pedidos duplicados y sobreventa.
- Historial de pedidos del cliente.
- Consulta del estado de los pedidos.
- Panel administrativo para gestionar pedidos.
- Actualización de estados mediante transiciones válidas.
- Protección de los datos privados de cada cliente.
- Validación de mayoría de edad antes de confirmar pedidos.

No confiar en precios, descuentos ni totales enviados por el frontend.

No integrar servicios de pago reales sin autorización. Si no existe un proveedor configurado, implementar únicamente la selección y registro del método de pago, sin simular cobros exitosos.

# 5. Subagente 4 — HU05: Asistente de inteligencia artificial

Rama: feat/hu05-chatbot

Implementar frontend, backend, documentación y pruebas para:

- Botón flotante ubicado abajo a la izquierda.
- Ventana de conversación.
- Envío y recepción de mensajes.
- Historial de conversación.
- Consultas sobre recetas e ingredientes.
- Consultas sobre características de los productos.
- Recomendaciones relacionadas con el catálogo real.
- Alternativas sin alcohol.
- Integración con el proveedor de IA existente o mediante una interfaz configurable.
- Manejo de errores y tiempos de espera.
- Protección de las claves de API.
- Limitación de solicitudes.
- Validación de entradas.
- Respuestas responsables y restricciones de edad.

No inventar precios, disponibilidad ni productos inexistentes.

No instalar un proveedor de pago ni generar gastos sin autorización.

# 6. Subagente 5 — Auditoría e integración

Rama: test/integration

Una vez disponibles las implementaciones anteriores:

- Revisar los cambios de todos los subagentes.
- Comparar cada funcionalidad con los criterios de aceptación originales.
- Detectar errores, duplicaciones y problemas de arquitectura.
- Revisar autenticación, autorización y seguridad.
- Comprobar la compatibilidad entre modelos y migraciones.
- Verificar la comunicación entre React, Flask y MySQL.
- Ejecutar pruebas unitarias y de integración.
- Ejecutar las validaciones establecidas en AGENTS.md.
- Comprobar la compilación del frontend.
- Comprobar el funcionamiento de Swagger.
- Verificar el funcionamiento de la HU01 para detectar regresiones.
- Preparar un informe de criterios cumplidos y pendientes.

# 7. Reglas obligatorias para todos los subagentes

- Respetar AGENTS.md.
- Mantener la arquitectura modular existente.
- Utilizar las tecnologías ya establecidas en el proyecto.
- Utilizar exclusivamente pnpm para el frontend.
- Reutilizar componentes y servicios existentes.
- Evitar dependencias innecesarias.
- Mantener una interfaz visual coherente con PlusBar.
- No modificar funcionalidades ajenas a la historia asignada sin coordinación.
- No sobrescribir el trabajo de otros agentes.
- No eliminar datos existentes.
- No utilizar credenciales reales en el código.
- No exponer tokens, contraseñas ni claves de API.
- No utilizar datos simulados como sustituto de funcionalidades reales.
- Registrar los prompts realmente utilizados.
- Mantener los registros de IA dentro de los commits correspondientes.
- Organizar los cambios en commits atómicos mediante Conventional Commits.
- Solicitar autorización antes de realizar cada commit.
- No ejecutar push, merge ni modificar main sin autorización.
- No ejecutar comandos destructivos.

# 8. Coordinación de la ejecución

El agente principal deberá:

1. Analizar el proyecto y establecer una base común.
2. Crear los worktrees y ramas correspondientes.
3. Delegar HU02 y HU03 en paralelo, evitando modificaciones simultáneas de los mismos archivos.
4. Coordinar los contratos y modelos compartidos.
5. Delegar HU04 y HU05 cuando sus dependencias estén disponibles.
6. Supervisar el progreso y esperar los resultados reales de los subagentes.
7. Resolver incompatibilidades y coordinar las correcciones.
8. Delegar la auditoría final.
9. Presentar los cambios para su aprobación.
10. Preparar el orden de integración de las ramas.

No detener todo el trabajo por una incidencia que afecte exclusivamente a un subagente. Continuar con las tareas independientes.

Si el entorno no admite subagentes reales, informar la limitación antes de sustituirlos por otra estrategia.

# 9. Resultado esperado

Entregar PlusBar Online con todas las historias de usuario implementadas y verificadas.

Presentar un informe final que incluya:

- Subagentes utilizados.
- Historias de usuario completadas.
- Criterios de aceptación cumplidos y pendientes.
- Ramas y worktrees creados.
- Archivos modificados.
- Migraciones generadas.
- Endpoints implementados.
- Pruebas ejecutadas y resultados reales.
- Commits realizados y pendientes de autorización.
- Errores detectados y corregidos.
- Decisiones técnicas tomadas.
- Configuraciones externas pendientes.
- Orden recomendado de integración.
- Estado final del repositorio.

Comienza la ejecución. No te limites a generar un plan de implementación.
```

## Fuentes y contratos compartidos

Los criterios de [PO-7](https://lautarotonini-1786390720057.atlassian.net/browse/PO-7), [PO-8](https://lautarotonini-1786390720057.atlassian.net/browse/PO-8), [PO-9](https://lautarotonini-1786390720057.atlassian.net/browse/PO-9) y [PO-10](https://lautarotonini-1786390720057.atlassian.net/browse/PO-10) y sus subtareas guiaron la implementación funcional solicitada. Esas fichas describen el alcance académico de modelado. No incluyen adjuntos UML y no se encontró el diagrama en los archivos versionados. La concordancia con ese artefacto queda sin verificar.

El backend existente es FastAPI con SQLAlchemy, Alembic y MySQL. El frontend usa React y Vite. Los modelos `Product` y `Promotion` pertenecen a HU02. El precio se representa como decimal y el cálculo aplica el mayor descuento vigente, con inicio inclusivo y fin exclusivo. HU03 aporta el rol administrativo y su dependencia de autenticación. HU04 reutiliza el catálogo, precios, roles y titularidad de direcciones. La secuencia de revisiones acordada es `b61a3d881c43` → `c20400000002` → `d30400000003` → `e40400000004`.

## Worktrees

| Subagente | Rama | Directorio relativo |
| --- | --- | --- |
| `hu02` | `feat/hu02-catalog` | `build/worktrees/hu02-catalog` |
| `hu03` | `feat/hu03-product-management` | `build/worktrees/hu03-product-management` |
| `hu04` | `feat/hu04-orders` | `build/worktrees/hu04-orders` |
| `hu05` | `feat/hu05-chatbot` | `build/worktrees/hu05-chatbot` |
| `audit` | `test/integration` | `build/worktrees/integration` |

## Solución y archivos

Los cuatro subagentes implementaron sus historias y dejaron un registro de la delegación en su worktree. El coordinador copió los prerrequisitos sin crear commits y consolidó los routers, la navegación, la acción de agregar al carrito desde el catálogo y la prueba `backend/tests/test_commerce_flow.py`. La copia integrada incluye el proveedor de IA configurable, las recetas curadas y la opción local sobre inventario real. El pago queda pendiente y almacena el método elegido.

- HU02: [catálogo](../../hu02-catalog.md) y [prompt delegado](14-12-2026-implementa-hu02-catalogo.md).
- HU03: [administración](../../hu03-product-management.md) y [prompt delegado](14-12-2026-implementa-hu03-productos.md).
- HU04: [compras](../../hu04-orders.md) y [prompt delegado](14-12-2026-implementa-hu04-pedidos.md).
- HU05: [asistente](../../hu05-chatbot.md) y [prompt delegado](14-12-2026-implementa-hu05-asistente.md).
- [Contratos y secuencia de integración](../../hu02-hu05-integracion.md).
- [Auditoría independiente](../../hu02-hu05-auditoria.md) y [prompt delegado](14-12-2026-audita-hu02-hu05.md).

## Validaciones de integración

- Las 61 pruebas de HU01 pasaron en la revisión base.
- La copia integrada final aprobó 89 pruebas de backend, 8 de frontend, `compileall`, `pnpm lint`, `pnpm build` y la generación del SQL MySQL de Alembic. Swagger respondió `200`, publicó 22 rutas y mostró las dos alternativas de acceso al chat.
- En MySQL 8.0 temporal se aplicó la cadena completa y `alembic check` verificó la correspondencia de metadatos. Se probaron disponibilidad, descuentos, aislamiento, transiciones y reposición. En compras concurrentes de la última unidad se obtuvo un `201` y un `409`. Dos solicitudes de la misma cuenta con la misma clave devolvieron el mismo pedido y descontaron una sola unidad.
- En Edge sin ventana, Vite, FastAPI y MySQL 8.0 se probaron registro, mayoría de edad, sesión, perfil y direcciones de HU01, catálogo promocionado, carrito, confirmación, historial, cambio de estado por administración y asistente con recetas sin alcohol, productos reales e historial de conversación. Estas pruebas usaron una base aislada y el proveedor remoto quedó apagado.
- `pnpm.cmd` necesitó acceso autorizado a los bloqueos de su caché local. La instalación con `--offline --frozen-lockfile` funcionó en los cinco worktrees. Para MySQL se reutilizó el intérprete del entorno virtual del proyecto desde el worktree de integración.
- Durante la coordinación se evitó el bloqueo de rangos de InnoDB en la búsqueda de claves de idempotencia inexistentes y se protegió la reposición de stock durante la cancelación. La auditoría detectó que Swagger anunciaba Bearer obligatorio en el chat público. HU05 corrigió el esquema y agregó una prueba para ambas alternativas de acceso.

## Resultado y pendientes externos

Las cuatro historias están implementadas en sus worktrees y conectadas en la copia de integración local. El UML original y la validación con un proveedor de IA real quedan pendientes de los artefactos y credenciales autorizados. El checkout está preparado para registrar el método de pago sin cobro.

## Aprobaciones y commits

El desarrollador autorizó expresamente todos los commits de la entrega. Las ramas se organizan como una cadena de avances directos, con cambios propios en cada historia y una revisión final para la integración.

### Prompt de aprobación

```markdown
Autorizo todos los commits correspondientes a la implementación de HU02, HU03, HU04, HU05 y su integración.

- Mantén los commits atómicos y utiliza Conventional Commits en español.
- Incluye los registros de prompts correspondientes dentro de cada commit.
- Comprueba que los cambios de cada historia se encuentren en su rama correspondiente y no únicamente en test/integration.
- No incluyas archivos temporales, credenciales ni archivos de configuración sensibles.
- Verifica que no existan cambios duplicados entre las ramas.
- Conserva FastAPI como backend.
- Ejecuta nuevamente las pruebas después de completar los commits.
- Presenta el historial de Git con las ramas, commits y sus respectivos hashes.

No es necesario solicitar autorización individual para cada commit de esta entrega.

Todavía no autorizo push, merge a main ni eliminación de ramas o worktrees.

No marques como completadas las funcionalidades que todavía dependan de servicios externos.
```

- HU02: `feat(catalogo): agrega el catálogo público de productos`.
- HU03: `feat(backend): incorpora la gestión administrativa del catálogo`.
- HU04: `feat(pedidos): incorpora carrito, entregas e historial`.
- HU05: `feat(asistente): agrega el chat de catálogo y recetas`.
- Integración: `test(integracion): verifica el flujo de hu02 a hu05`.
