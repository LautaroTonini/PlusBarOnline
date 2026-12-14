# Integración de Gemini en PlusTender

- Fecha: 14-12-2026
- Rama: `feat/ai-provider`
- Problema: el asistente de HU05 ofrecía un adaptador HTTP genérico y un fallback local.
- Objetivo: incorporar Gemini como proveedor con lecturas acotadas y conservar el asistente y sus datos verificados.

## Prompt original del desarrollador

```text
Implementa la integración de inteligencia artificial real para PlusTender, el asistente virtual de PlusBar Online.

**Preparación**

- Lee AGENTS.md.
- Revisa la implementación existente de HU05.
- Revisa el catálogo, los modelos, servicios, repositorios y endpoints actuales.
- Crea la rama feat/ai-provider desde main actualizado.
- Utiliza subagentes especializados en backend, frontend, seguridad y pruebas.
- Reutiliza la implementación existente en lugar de desarrollar nuevamente el chatbot.

**Proveedor de inteligencia artificial**

- Utiliza Google AI Studio y Gemini API como proveedor principal de PlusTender.
- Utiliza el SDK oficial de Python `google-genai`.
- Implementa `GeminiProvider` mediante el patrón Strategy.
- Reutiliza la arquitectura del chatbot existente.
- Permite configurar el modelo mediante variables de entorno.
- Utiliza inicialmente un modelo Gemini Flash-Lite disponible en el nivel gratuito.
- Verifica la disponibilidad del modelo mediante la API oficial.
- Implementa Function Calling para consultar el catálogo, buscar productos, comprobar stock y obtener promociones vigentes.
- Limita las funciones disponibles a operaciones de lectura autorizadas.
- Implementa respuestas estructuradas y valida los identificadores de productos contra MySQL.
- Configura límites de solicitudes, tokens y tiempos de espera.
- Maneja los errores 429 por agotamiento de cuota.
- Conserva el fallback local cuando Gemini no esté disponible.
- No envíes información personal de los clientes a Google.
- No expongas la API Key al frontend.
- No actives la facturación ni contrates servicios de pago.
- Documenta la configuración de Google AI Studio en el README.
- Utiliza mocks en las pruebas automatizadas para evitar consumir la cuota gratuita.

Consulta la documentación oficial: [https://ai.google.dev/gemini-api/docs](https://ai.google.dev/gemini-api/docs)

**Comportamiento de PlusTender**

El asistente debe poder:

- Recomendar cócteles según los gustos y preferencias del usuario.
- Explicar recetas, ingredientes y preparación.
- Recomendar productos disponibles en el catálogo.
- Considerar presupuesto, stock, precios y promociones vigentes.
- Sugerir alternativas sin alcohol.
- Mantener el contexto de la conversación durante la sesión.
- Responder en español, utilizando un lenguaje natural.
- Reconocer cuando no dispone de información suficiente.
- Promover el consumo responsable.

**Integración con MySQL**

- Consulta los productos relevantes mediante los servicios y repositorios existentes.
- Proporciona al modelo únicamente el contexto comercial necesario.
- No envíes todo el catálogo en cada solicitud.
- No permitas que el modelo ejecute consultas SQL arbitrarias.
- No permitas que la IA modifique precios, stock, usuarios o pedidos.
- Verifica las recomendaciones contra los productos reales de la base de datos.
- Nunca inventes precios, promociones, disponibilidad o identificadores de productos.
- Excluye productos desactivados y evita recomendar productos agotados como disponibles.

**Frontend**

- Conserva el diseño existente de PlusTender.
- Muestra estados de carga mientras se genera una respuesta.
- Implementa manejo de errores y reintentos controlados.
- Mantén el historial de conversación durante la sesión.
- Muestra tarjetas de los productos recomendados con imagen, nombre, precio y enlace al catálogo.
- Permite acceder al producto o agregarlo al carrito mediante las funcionalidades existentes.
- Garantiza el funcionamiento en dispositivos móviles.
- No renderices HTML generado por la IA sin sanitización.

**Seguridad y rendimiento**

- Implementa protección contra prompt injection.
- Limita la longitud de los mensajes y el historial.
- Conserva o mejora el rate limiting existente.
- Configura tiempos de espera y límites de tokens.
- Evita enviar información personal o credenciales al proveedor.
- Implementa un mecanismo de fallback local cuando el proveedor no esté disponible.
- Evita registrar claves API o información sensible.
- Valida las respuestas estructuradas del proveedor.

**Pruebas**

Comprueba:

- Conexión con el proveedor mediante pruebas controladas.
- Recomendaciones basadas en productos reales.
- Exclusión de productos desactivados y agotados.
- Exactitud de precios y promociones.
- Conservación del contexto conversacional.
- Recomendaciones sin alcohol.
- Manejo de errores del proveedor.
- Timeout y rate limiting.
- Funcionamiento sin clave API mediante fallback.
- Intentos de prompt injection.
- Integración entre frontend y backend.

Utiliza mocks para las pruebas automatizadas, evitando consumir la cuota del proveedor.

Ejecuta todas las pruebas existentes y las nuevas pruebas. Utiliza pnpm para el frontend.

**Documentación**

- Actualiza el README con las instrucciones para configurar el proveedor.
- Actualiza .env.example sin incluir credenciales reales.
- Documenta la arquitectura y cómo incorporar otros proveedores.
- Actualiza Swagger cuando corresponda.
- Registra los prompts realmente utilizados por el agente principal y los subagentes según AGENTS.md.

Realiza commits atómicos siguiendo Conventional Commits y solicita autorización antes de cada commit.

No realices push ni merge sin autorización.

Al finalizar, presenta los cambios realizados, las pruebas ejecutadas, los resultados y los pasos necesarios para configurar la clave API.
```

## Prompts de asignación y coordinación

### Seguridad

```text
Realiza revisión especializada de seguridad y privacidad de HU05 y diseña controles para la integración Google Gemini del usuario. Revisa las opciones para no enviar PII o secretos mediante chat libre/historial, prompt injection, uso de tools, datos públicos, logging, cuota y timeout; consulta privacidad oficial del nivel gratuito cuando sea necesario. Solo lectura, no edites archivos ni hagas Git. Envía recomendaciones accionables pronto al principal y al backend, luego revisa su implementación cuando se lo solicite. Conserva y reporta literalmente cualquier prompt de coordinación que envíes.

Revisa ahora de nuevo el diff real de backend y frontend para PlusTender, de solo lectura; si el provider todavía está en escritura continúa con la proyección, configuración y frontend, y comprueba el provider cuando esté visible. Busca defectos concretos, sobre todo salida del SDK, redirecciones, secretos, edad, precio verificado, herramientas y concurrencia. Devuélveme hallazgos con gravedad y archivos. Envíame también el texto literal de tus mensajes al agente backend para el registro de prompts.
```

### Backend

```text
Implementa la Strategy GeminiProvider y su integración HU05, con SDK google-genai, lectura autorizada, outputs validados, timeouts/cuota/fallback, y el comando explícito de verificación de modelo por API oficial. Eres responsable de backend/app/** código productivo excepto configuración, backend/requirements.txt, .env y pruebas, que tomaré yo y pruebas. Conserva contrato API frontend, puedes agregar image_url a tarjeta y documentar Swagger en endpoint. Coordina configuración y contratos conmigo de inmediato, coordina con seguridad/pruebas. No configures claves ni facturación, no hagas Git. Antes de elegir modelo consulta al principal para confirmar modelo con nivel gratuito. Reporta prompts de coordinación literales.

Confirmo gemini-3.1-flash-lite estable con nivel gratuito. Configuraré Settings.chat_provider_api_key (CHAT_PROVIDER_API_KEY, SecretStr), chat_provider_model (default gemini-3.1-flash-lite), chat_provider_timeout_seconds (default 8), chat_provider_max_output_tokens (default 256), chat_provider_quota_cooldown_seconds (default 60), chat_rate_limit_per_minute (existente). Proveedor Gemini solo para adultos autenticados; visitantes fallback local. Envía solo señales de vocabulario finito, presupuesto numérico y referencias opacas/de catálogo acotadas, jamás preguntas, historial ni datos de usuario. Usa dos fases separadas de function calling y salida estructurada, sin llamadas automáticas; valida tool args/IDs, falla cerrado. Conserva testabilidad por cliente SDK inyectable; avísame nombre exacto del CLI. Haré instalación de google-genai y config; averiguo sobre tests legacy.

Confirmo modelo y tu naming GEMINI_API_KEY, GEMINI_MODEL, GEMINI_MAX_OUTPUT_TOKENS (512), GEMINI_COOLDOWN_SECONDS (60) más CHAT_PROVIDER_TIMEOUT_SECONDS (8). Retira el cliente legado inseguro: las pruebas específicas del transporte se migrarán a mocks de SDK, manteniendo cobertura de sus garantías y del fallback. No debe quedar camino de enviar texto libre. CLI app.verify_gemini confirmado. Proyecta datos comerciales numéricos, IDs, etiquetas finitas y sin texto editable; compón prosa local a partir de selección validada para asegurar hechos comerciales.

Para evitar cruces: aplica la decisión de mi mensaje anterior con settings gemini_* y sin legado. Pruebas ya tiene asignada la migración de los casos de transporte. El SDK en PyPI documenta una transición mayor 3.x; instalaré la versión que resuelva PyPI local y aviso para confirmar firmas de integración.

PyPI instaló google-genai 3.9.0; fijaré >=3.9,<4. Verifica firmas contra esa versión. En este entorno no hay GEMINI_API_KEY/GOOGLE_API_KEY; la configuración anterior sí tenía una clave de otro proveedor y no la reutilizaremos. Asegura endpoint Gemini Developer API fijo, sin descubrimiento de credenciales implícitas ni redirecciones con clave, y que errores SDK no se registren con payload.

La validación de presupuesto puede quedarse íntegramente en MySQL y revalidación final. Cambia budget_ars en la proyección a un booleano budget_applied (o elimínalo) para no transmitir números ingresados por el usuario que pudieran confundirse con PII. Los precios en las herramientas deben venir de MySQL. Confirma tools/read-only y la nueva proyección con pruebas.

En la búsqueda local revisa el caso general «¿Qué promociones vigentes hay?» y «solo productos con promociones vigentes»: palabras como vigente/vigentes/solo no deberían convertir una consulta genérica en búsqueda imposible. También revisa que un seguimiento «¿y sin alcohol?» conserve la intención sin alcohol en el siguiente turno elíptico, especialmente tras un presupuesto.

En 3.9 el SDK usa httpx2 por defecto; pasar httpx.AsyncHTTPTransport vía async_client_args puede mezclar tipos y excepciones. Según PyPI usa HttpOptions(httpx_async_client=httpx.AsyncClient(...)) explícito, con trust_env=False y follow_redirects=False; verifica cierre y un mock de transporte del SDK real. Revisa además que la segunda fase de JSON acepte el turno previo con tool responses sin tools declaradas o usa un nuevo prompt estructurado con el resultado numérico validado para evitar depender del modo combinado preview.

Seguridad verificó el SDK real con MockTransport y host/redirect; compartió el caso adicional «hasta $0» que hoy se interpreta sin límite, incorpora 0 como presupuesto explícito. Valida también que «algo sin alcohol» (sin keywords) se conserve en el seguimiento elíptico como te adelanté.

Seguridad advierte que los args transportados en Struct del SDK pueden devolver un entero como 12.0. Normaliza solo floats integrales finitos de product_ids antes de Pydantic strict, sin aceptar strings, bools ni fracciones, y sigue verificando IDs autorizados. El SDK hace esto en Function Calling automático, que aquí está deshabilitado.

El smoke con MySQL 8 y SDK real simulado ya pasó con tu última versión. Envíame ahora tus mensajes con pedidos o instrucciones de coordinación literales para completar el historial antes de pedir aprobación.
```

### Frontend

```text
Implementa el frontend de PlusTender reutilizando HU05 y su diseño. Historial acotado de sesión, loading, errores y reintentos controlados, tarjetas de imagen/nombre/precio y navegación al catálogo, carrito mediante componentes existentes, móvil, render seguro. Eres responsable solo de frontend/src/**, coordina contrato de image_url con backend, informa escenarios para el agente de pruebas. No hagas Git. Reporta literalmente tus prompts de coordinación.
```

### Pruebas

```text
Nueva tarea para PlusTender, encárgate de pruebas backend y frontend y solo edita backend/tests y frontend/tests. Conserva pruebas HU05 de comportamiento y migra exclusivamente los casos del proveedor HTTP retirado a mocks del SDK Gemini. Cubre tools lectura/IDs, stocks y precio/promos, privacidad e injection, límite/cooldown 429/timeout/fallback, contexto con y sin alcohol, CLI models.get, y frontend HU05 visual/integración según contrato. Settings GEMINI_API_KEY, GEMINI_MODEL, GEMINI_MAX_OUTPUT_TOKENS, GEMINI_COOLDOWN_SECONDS y CHAT_PROVIDER_TIMEOUT_SECONDS. Coordina APIs con backend/frontend. Ejecuta suites sin llamadas reales ni claves. No hagas Git. Reporta prompts de coordinación literales. Si observas flakes preexistentes en otros archivos, informa y no los edites.

Mi validación MySQL 8 + SDK oficial con transporte simulado pasó, frontend 14/14 + lint/build, y estoy ejecutando suite backend completa. Al terminar tus pruebas envíame los pedidos/instrucciones de coordinación textuales y los cambios finales cubiertos para el registro.
```

## Coordinación de los subagentes

De seguridad a backend.

```text
Controles por privacidad y Google gratuito: no reutilices ChatContext.provider_payload() actual (envía mensaje/historial crudos); proyecta localmente intención, gustos desde vocabulario cerrado, presupuesto validado y referencias a IDs de catálogo/recetario, sin tokens arbitrarios del usuario. Limita Gemini a adultos autenticados con validate_adult (términos oficiales https://aistudio.google.com/docs/terms); extiende ChatContext con elegibilidad independiente de alcohol_allowed manteniendo mocktails para adultos. Solo herramientas lectura, top N/rounds acotados, registro fijo sin endpoints/SQL dinámicos; valida IDs contra candidatos devueltos y consulta MySQL nueva al responder. Proyecta datos comerciales públicos sin descripción/URL; 429 sin retries automáticos y cooldown. El modelo público estable gemini-3.1-flash-lite figura en nivel gratuito. Dos fases (tools y JSON final deshabilitando tools) evitan depender del modo combinado preview.
```

De frontend a backend.

```text
Para las tarjetas PlusTender conservaré el contrato de ChatProduct (id, name, brand, category, description, price, discount_percent, is_alcoholic), interpretaré price como precio final ya validado y agregaré lectura de image_url nullable. ¿Confirmas esos campos y que products incluye solo stock disponible? Para limitar reintentos consumiré el Retry-After existente en 429 del endpoint local y usaré fallback si CORS todavía no lo expone.
```

De frontend a pruebas.

```text
ChatAssistant.jsx seguirá default HU05 global, launcher y heading PlusTender. Click tarjeta “Ver en el catálogo” agrega /catalogo?q=<name> y aplica búsqueda, “Agregar al carrito” reutiliza CatalogActions con POST actual (si invitado, “Ingresar para comprar”). Estados “Consultando…”, aviso de fallback existente, error 429 con Retry-After bloquea envíos hasta vencer, mensaje restaurado y “Reintentar” manual para fallos transitorios. Historial solo memoria (20 turnos visibles, 4 preguntas previas al enviar); limpia o cambia cuenta para reiniciar. Probaré lint/build. Para SSR del panel abierto conviene navegador por estado inicial cerrado, pero puedo exponer un componente de tarjeta reusable si lo necesitas.

ApiError expone `retryAfter` como string HTTP `Retry-After` bruto o null. `ChatAssistant` sigue default global. Ya puedes probar que el launcher se llama PlusTender cuando termine mi parche inmediato. Los selectores .chat-launcher, .chat-window, #plusbar-chat-input se conservan.

Con el frontend implementado, `pnpm.cmd test` pasó 14/14. Hubo un aviso Devframe EADDRINUSE en los dos tests que crean Vite. Para que no inicien el plugin del config real en paralelo, puedes usar `configFile: false, plugins: [react()]` al crear Vite en tu prueba e importar el plugin instalado, si te sirve.
```

De backend a frontend.

```text
Confirmo ChatProduct más image_url nullable, price final y products solo stock activo disponible. Retry-After servidor lo expone vía CORS; aviso si conviene otro cambio.
```

De backend al agente principal, antes de decidir el retiro del adaptador anterior.

```text
Backend mantendrá el proveedor HTTP legado (tests existentes) detrás de una Strategy compatible; Gemini tiene prioridad con GEMINI_API_KEY. Necesito settings gemini_api_key: SecretStr, gemini_model: str, gemini_max_output_tokens: int (default 512, recomendado 128–1024), chat_provider_timeout_seconds existente y gemini_cooldown_seconds: int (default 60, 1–300), conservar chat_provider_* existentes. SDK verificación explícita `python -m app.verify_gemini` usando models.get sin generar contenido. Se aplicará Gemini solo a adultos autenticados según términos públicos; invitados siguen con fallback local. Seguridad recomienda gemini-3.1-flash-lite gratuito. ¿Confirmas modelo y settings? Salida contrato conservado más `image_url`.

Adopto tus campos chat_provider_* y CLI `python -m app.verify_gemini`. Para preservar el proveedor legado (tests y callers), propongo mantener chat_provider_url existente como selección explícita de estrategia legado; sin URL y con CHAT_PROVIDER_API_KEY se elige Gemini. Si quieres eliminar legado, necesitaría editar/retirar cobertura anterior, a coordinar con pruebas. Implemento `build_chat_provider(config)` usando URL no vacía para legado de momento.
```

De backend a pruebas.

```text
Plan confirmado: `app.services.gemini_provider.GeminiProvider(config, client_factory=...)` con ejecución async via `client.aio.models.generate_content` y `client.aio.models.get`; mockear `app.state.chat_provider` mediante instancia con fábrica fake. Settings `gemini_api_key`, `gemini_model`, `gemini_max_output_tokens`, `gemini_cooldown_seconds`, `chat_provider_timeout_seconds`. Gemini solo para adultos autenticados, nunca raw chat/PII, apagado sin clave. Herramientas `search_products` (args `{}`), `check_stock`/`get_active_promotions` (args `{"product_ids":[...]}` contra IDs previos). Dos llamadas máximas de generación: herramientas primer turno, JSON final sin herramientas segundo turno. Output exactamente product_ids/recipe_ids, posibilidad de preferred tone omitida, prosa generada localmente. CLI `python -m app.verify_gemini` llama models.get; fakes pueden suministrar `supported_actions=['generateContent']`. Te confirmo pronto firma efectiva con SDK.

Primera generación incluye `contents` como lista `types.Content` con un JSON en `parts[0].text` y `catalog_candidate_ids` (hasta 6 IDs) permitidos para las 3 herramientas desde la primera llamada; nunca raw. Se anexan `types.Content` de Gemini (candidato) y las respuestas de herramientas `Part.from_function_response`. `search_products` args `{}` devuelve `{products:[{id, category, price_ars, discount_percent, available, is_alcoholic}]}`; check_stock responde `{products:[{id, available}]}`; get_active_promotions devuelve `{products:[{id, discount_percent}]}`. El fake expone `aio` como async context manager y `models.generate_content/get`; result candidato puede construirse con `types.GenerateContentResponse`; SDK errors.APIError.code == 429 abre cooldown usando `monotonic` de gemini_provider. Validaré selecciones con IDs permitidos y stock nuevamente; los casos inválidos pasan a local.

Código base listo. Cambio de implementación: JSON final se genera en una segunda llamada sin tools ni turno crudo de Gemini. El contents[0].parts[0].text mantiene el primer JSON y contents[0].parts[1].text es JSON `{"tool_results":[{"name":"search_products","result":{"products":[...]}}]}`. El parámetro de GLB `budget_ars` pasa a booleano `budget_applied`; el presupuesto exacto permanece en MySQL. `app.verify_gemini.main()` usa variable `settings` y `GeminiProvider` importada; puedes parchear `gemini_provider.genai.Client` o CLI.GeminiProvider con clase que use fábrica. Excepción 429 `errors.APIError(429,{"error":{"message":"..."}})`, gemini_provider.monotonic es referencia de reloj.
```

De pruebas a backend.

```text
Necesito contrato previsto de módulos y funciones Gemini, configuración del cliente y herramienta, mocks y CLI de verificación para preparar las pruebas. Probaré el endpoint real con SDK simulado y el flujo HU05 actual. Avísame cuando definas nombres o interfaces.

¿Los IDs opacos y herramientas quedan disponibles para check_stock/get_active_promotions junto a search_products en la primera respuesta, o habrá rondas para que el SDK consuma sus IDs tras search? Para probar el contrato necesito formato del `contents` y respuesta de herramientas, y cómo se expone el reloj o manejas el cooldown/errores.

Para CLI propongo monkeypatch de `app.verify_gemini.settings` y de la fábrica SDK real (`gemini.Client` o equivalente) para ejecutar `main()` y verificar `models.get`/salida/errores. Confirma cuando estén los símbolos efectivos.
```

De pruebas a frontend.

```text
Necesito contrato previsto de componentes, acceso HU05 global, estados y manejo de sesión para preparar pruebas frontend. Tengo pensado SSR y, si el entorno lo permite, integración con navegador local. Avísame cuando definas nombres o interfaces.

Agregaré pruebas persistentes SSR que monten App real en varias rutas y prueben el launcher, más prueba de `Retry-After` si lo expone ApiError. Para interacción intentaré Edge local con fetch interceptado por CDP. Confírmame nombre de campo de `ApiError`; conservar el componente de tarjetas interno está bien.
```

## Solución y archivos

- Rama creada desde `9dd3731`, revisión de `main` confirmada en GitHub.
- Adaptador y contrato de Strategy en `backend/app/services/gemini_provider.py` y `chat_provider.py`. Endpoint y cableado en `backend/app/api/chat.py` y `backend/app/main.py`. El comando `backend/app/verify_gemini.py` usa la API de metadatos del modelo.
- Proyección, presupuesto, contexto y validación final del catálogo en `backend/app/services/chat.py`, `backend/app/schemas/chat.py`, `backend/app/repositories/catalog.py` y `backend/app/services/pricing.py`. Gemini recibe identificadores, preferencias enumeradas y datos comerciales verificados, sin texto libre de usuarios.
- Configuración y dependencia en `backend/app/config.py`, `backend/.env.example` y `backend/requirements.txt`.
- Panel y estilos en `frontend/src/components/ChatAssistant.jsx` y `ChatAssistant.css`. Imágenes y acciones compartidas con el catálogo en `ProductImage.jsx`, `ProductCard.jsx` y `CatalogActions.jsx`. Navegación y espera de reintentos en `frontend/src/pages/CatalogPage.jsx` y `frontend/src/api/client.js`.
- Pruebas en `backend/tests/test_chat.py` y `frontend/tests/plustender.test.js`. Guías en `README.md`, `backend/README.md` y `docs/hu05-chatbot.md`.

## Validaciones

- Google documenta `gemini-3.1-flash-lite` como estable, con nivel gratuito, Function Calling y salida estructurada. El comando de verificación probó `models.get` con transporte simulado y, al ejecutarlo con la configuración local, informó que se necesita una clave Gemini. Falta consultar la disponibilidad para el proyecto del desarrollador con una clave propia. [Gemini 3.1 Flash-Lite](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite) · [Precios](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite) · [Models API](https://aistudio.google.com/api-reference/models)
- MySQL 8.0.44 aislado y SDK oficial 3.9.0 con transporte simulado verificaron la lectura de metadatos, dos fases, consultas de catálogo, selección JSON, promoción, imagen y carrito. La revisión de seguridad comprobó host fijo, rechazo de redirecciones y pausa tras un 429 simulado.
- Las 14 pruebas de frontend, lint y build pasaron. Edge en un viewport de 390×740 comprobó carga, imagen, recetas, ofertas, espera de reintentos, historial, acceso al catálogo y carrito con API simulada.
- Pasaron las 21 pruebas de HU05 con la API local y el SDK simulado. La ejecución completa final registró 110 aprobadas y tres errores de preparación en `test_product_admin.py`. El mismo problema apareció en una ejecución anterior de `test_commerce_flow.py`. Los fixtures existentes generan contraseñas aleatorias sin asegurar el símbolo requerido. Tras reejecutar los tres casos que fallaron al final con `pytest --lf`, los tres pasaron. Las 113 pruebas pasaron entre la ejecución completa y la reejecución.
- Pasaron la compilación de Python, `pip check` y `git diff --check`.

## Aprobaciones y commits

- El desarrollador aprobó el commit el 14-12-2026 después de pedir que PlusTender quedara utilizable.
- Mensaje aprobado: `feat(plustender): integra gemini con el catálogo verificado`.

## Seguimiento del desarrollador

```text
Comprueba por que me dice que el servicio de ia no esta disponible
```

Con la clave configurada en el backend, la API oficial confirmó que
`gemini-3.5-flash-lite` admite generación. Una solicitud sintética de diagnóstico
reprodujo el HTTP 400. El SDK enviaba los 8 segundos del límite local como plazo
de servidor, y Gemini exigía al menos 10 segundos. Se retiró el parámetro del
SDK y se conservaron los límites del transporte y de `asyncio`. La prueba de
regresión usa el SDK con transporte simulado para comprobar que la solicitud
sale sin ese encabezado.

El tiempo local predeterminado pasó a 15 segundos para completar las dos fases.
Después del cambio, Gemini 3.5 devolvió HTTP 503 por alta demanda en el diagnóstico.
La misma consulta real con Gemini 3.1 Flash-Lite completó la llamada de
herramienta y la selección estructurada en 3,09 segundos. Las 22 pruebas de chat
pasaron y la configuración de la clave y el modelo en `backend/.env` quedó intacta.

```text
Dejalo utilizable, luego realiza el commit
```

Se configuró `GEMINI_MODEL=gemini-3.1-flash-lite` en el archivo local ignorado por
Git. La clave quedó intacta. Con esa configuración, una prueba real con datos
ficticios completó la lectura y la selección estructurada en 11,52 segundos.
El backend local respondió en `/api/health`.

Antes del commit pasaron la compilación, las 14 pruebas del frontend, lint y
build. La suite completa de backend dio 113 aprobadas y un error intermitente
del fixture de administración descrito arriba. Ese caso pasó en la primera
reejecución y completó las 114 pruebas.
