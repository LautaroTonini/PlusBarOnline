# HU05 — Asistente del catálogo

El botón **Asistente** está en el extremo inferior izquierdo. La conversación muestra recetas, ingredientes y tarjetas de productos disponibles. Se conserva en memoria mientras se navega y se reinicia al recargar, limpiar el historial o cambiar de cuenta.

## API

`POST /api/v1/chat/messages` recibe `message` y hasta cuatro `recent_questions`. Cada texto admite de 2 a 400 caracteres. El cuerpo tiene un máximo de 16 KiB. Swagger documenta el endpoint y sus respuestas.

- `200` devuelve `answer`, `recipes`, `products` y `provider_unavailable`.
- `401` indica que se proporcionó una sesión inválida.
- `413` indica un cuerpo demasiado grande y `422` un mensaje inválido.
- `429` indica que se agotó la cuota y devuelve `Retry-After`.

Una sesión JWT activa con mayoría de edad permite consultar sugerencias con alcohol. Invitados y menores reciben alternativas sin alcohol, al igual que quienes las soliciten expresamente. El precio final y el stock se consultan en el catálogo real y se verifican nuevamente antes de componer la respuesta.

## Proveedor opcional

El asistente puede responder con recetas curadas y consultas al catálogo sin configurar un proveedor. Si se autoriza el uso de un servicio compatible con Chat Completions, configurá conjuntamente `CHAT_PROVIDER_URL` (URL HTTPS completa del endpoint), `CHAT_PROVIDER_MODEL` y `CHAT_PROVIDER_API_KEY` en el backend. `CHAT_PROVIDER_TIMEOUT_SECONDS` vale 5 por defecto y `CHAT_RATE_LIMIT_PER_MINUTE` vale 12. El límite de tiempo abarca la conexión y la respuesta. Se permiten hasta cuatro llamadas simultáneas al proveedor por proceso. [Referencia de Chat Completions](https://developers.openai.com/api/reference/resources/chat)

El servicio externo recibe la consulta reciente y un conjunto acotado de referencias. La aplicación conserva el control de las recetas y tarjetas que muestra. Solo admite IDs del conjunto ofrecido y verifica su disponibilidad en la base antes de responder. Ante un fallo del proveedor, responde con las opciones locales y señala la contingencia. La integración se puede verificar con transporte HTTP de prueba.

La cuota por cliente se aplica a la IP que recibe FastAPI. El tope total es de 240 solicitudes por minuto y el contador reside en cada proceso; en despliegues con varios procesos, el límite global depende de la infraestructura compartida.
