# HU05 — PlusTender

El botón **PlusTender** está en el extremo inferior izquierdo. La conversación muestra recetas, ingredientes y tarjetas de productos disponibles con accesos al catálogo y al carrito. Se conserva en memoria mientras se navega y se reinicia al recargar, limpiar el historial o cambiar de cuenta. Se guardan hasta 20 turnos y se envían al backend hasta cuatro preguntas anteriores para resolver seguimientos.

## API

`POST /api/v1/chat/messages` recibe `message` y hasta cuatro `recent_questions`. Cada texto admite de 2 a 400 caracteres. El cuerpo tiene un máximo de 16 KiB. Swagger documenta el endpoint y sus respuestas.

- `200` devuelve `answer`, `recipes`, `products` y `provider_unavailable`.
- `401` indica que se proporcionó una sesión inválida.
- `413` indica un cuerpo demasiado grande y `422` un mensaje inválido.
- `429` indica que se alcanzó el límite local y devuelve `Retry-After`. El frontend respeta esa espera antes de permitir otro envío.

Una sesión JWT activa con mayoría de edad permite consultar sugerencias con alcohol. Invitados y menores reciben alternativas sin alcohol, al igual que quienes las soliciten expresamente. El precio final y el stock se consultan en el catálogo real y se verifican nuevamente antes de componer la respuesta.

## Gemini y respuestas locales

Una instancia de `GeminiProvider` implementa la estrategia del proveedor mediante el SDK oficial `google-genai`. El endpoint habilita esa estrategia solo para usuarios autenticados que cumplen la mayoría de edad. Si falta una clave, Gemini supera el tiempo de espera, la cuota se agota o la salida no es válida, el asistente usa el catálogo y el recetario locales. El indicador `provider_unavailable` señala una contingencia cuando correspondía consultar Gemini.

La preparación de la consulta se realiza en el backend. Las preguntas y el historial solo se procesan localmente para extraer intención, preferencias reconocidas, presupuesto y referencias pertinentes. Gemini recibe una proyección acotada con datos comerciales y puede solicitar lecturas delimitadas de catálogo, búsqueda, stock y promociones. El resultado estructurado selecciona referencias. El backend verifica identificadores, stock, precios, promociones y condiciones de edad usando MySQL, y compone la respuesta con datos verificados. El nivel gratuito puede usar las entradas y respuestas para mejorar los productos de Google. [Términos de Gemini](https://aistudio.google.com/docs/terms#data-use-unpaid) · [Function Calling](https://aistudio.google.com/docs/function-calling) · [Salidas estructuradas](https://aistudio.google.com/docs/structured-output)

| Variable de backend | Valor predeterminado | Alcance |
| --- | --- | --- |
| `GEMINI_API_KEY` | Vacío | Habilita el proveedor con una clave del proyecto de Google AI Studio. |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Identificador verificado con `python -m app.verify_gemini`. |
| `GEMINI_MAX_OUTPUT_TOKENS` | 512 | Máximo de salida por generación. |
| `GEMINI_COOLDOWN_SECONDS` | 60 | Pausa de nuevas llamadas al proveedor ante un 429 de Gemini. |
| `CHAT_PROVIDER_TIMEOUT_SECONDS` | 15 | Límite local en segundos para las dos fases de una consulta con Gemini. |
| `CHAT_RATE_LIMIT_PER_MINUTE` | 12 | Límite por cliente e IP observada por FastAPI. |

El tope local es de 240 solicitudes por minuto por proceso y se permiten hasta cuatro consultas simultáneas al proveedor por proceso. Los límites de Google se aplican al proyecto, según el modelo y el nivel de servicio. Las pruebas automatizadas simulan la API. [Límites de Gemini](https://aistudio.google.com/docs/rate-limits) · [Models API](https://aistudio.google.com/api-reference/models).

## Agregar otro proveedor

Implementa el contrato de estrategia de `backend/app/services/chat_provider.py` y selecciona la implementación al construir la aplicación. Usa la misma proyección acotada y el esquema de referencias. El adaptador debe traducir las fallas del proveedor a `ProviderUnavailable` y mantener los límites de ejecución. El endpoint, la validación final de referencias, las lecturas de MySQL y el fallback viven en la aplicación y se comparten entre estrategias. Prueba el adaptador con un cliente simulado.
