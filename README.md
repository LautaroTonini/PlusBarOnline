# PlusBarOnline

## Inicializar MySQL y cargar el catálogo de demostración

Desde `backend/`, activa el entorno virtual, instala las dependencias y configura
`backend/.env` a partir de `backend/.env.example`. Usa un esquema MySQL de desarrollo
o pruebas para los datos de demostración.

```powershell
python -m app.seed
python -m app.seed_products
```

El primer comando prepara el esquema configurado y aplica las migraciones de
Alembic. El segundo valida `backend/data/products.json` y
`backend/data/promotions.json`, y carga 120 productos con precios de demostración en
ARS. Incluye 10 productos sin stock, 5 desactivados y 24 promociones. A la fecha
de la primera carga exitosa (UTC), 20 están vigentes, 2 vencidas y 2 son futuras.

El catálogo se carga en una sola transacción. Se conservan los productos
existentes que coincidan por nombre, marca y categoría, y sus promociones que
se solapen con las de demostración. Una vez registrada la carga inicial en MySQL,
el comando omite el catálogo completo en las ejecuciones sucesivas y mantiene
los precios, el stock, los metadatos y las vigencias guardadas. El comando
informa los productos y promociones insertados, los omitidos y los errores.
El frontend sirve un placeholder local por categoría.

Consulta la [guía del backend](backend/README.md) para la configuración y las
pruebas, y la [guía del frontend](frontend/README.md) para iniciar la interfaz.

## PlusTender con Gemini

1. Crea una clave en [Google AI Studio](https://aistudio.google.com/apikey) para
   un proyecto del nivel gratuito con la facturación desactivada.
2. Desde `backend/`, activa el entorno virtual, instala las dependencias con
   `python -m pip install -r requirements.txt` y configura `backend/.env`.

   ```dotenv
   GEMINI_API_KEY=
   GEMINI_MODEL=gemini-3.1-flash-lite
   ```

   Guarda la clave en `GEMINI_API_KEY` únicamente en el entorno del backend.
   La [tabla oficial de precios](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite)
   incluye este modelo en el nivel gratuito.
3. Ejecuta `python -m app.verify_gemini` desde `backend/`. Consulta los metadatos
   del modelo con la clave configurada mediante la API oficial. La verificación
   prescinde de la generación de respuestas.
4. Inicia el backend y el frontend. Abre **PlusTender** e inicia sesión con
   una cuenta adulta para usar Gemini. El asistente local atiende a visitantes y
   también funciona cuando dejas `GEMINI_API_KEY` vacía.

Si migras desde la configuración antigua del asistente, reemplaza
`CHAT_PROVIDER_URL`, `CHAT_PROVIDER_API_KEY` y `CHAT_PROVIDER_MODEL` por las variables
de Gemini. Usa una clave emitida para Gemini por Google AI Studio.

Consulta la [arquitectura, límites y fallback de PlusTender](docs/hu05-chatbot.md).

## Pruebas de extremo a extremo

Playwright ejecuta las cinco historias contra el frontend compilado, la API real
y una base MySQL exclusiva de pruebas. La matriz cubre Chromium, Firefox y WebKit
en escritorio, tablet y móvil. Gemini usa un SDK simulado en el servidor de
pruebas. Consulta [cómo ejecutar la suite y qué cubre](docs/e2e.md).
