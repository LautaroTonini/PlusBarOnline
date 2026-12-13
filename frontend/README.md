# Frontend de PlusBar Online

Desde `frontend/`, instala las dependencias con pnpm e inicia Vite.

```powershell
pnpm install
pnpm dev --strictPort
```

Abre [PlusBar Online](http://localhost:5173). La pantalla inicial comprueba el estado de `/api/health` y muestra si puede comunicarse con el backend. Inicia FastAPI siguiendo la [guía del backend](../backend/README.md).

El frontend usa `http://127.0.0.1:8000` por defecto. Para usar otra URL, copia `.env.example` a `.env` y ajusta `VITE_API_URL` antes de iniciar Vite o generar el build. Si cambia el origen desde el que se sirve el frontend, actualiza `CORS_ORIGINS` en el backend.

React Router define la ruta inicial y una pantalla para rutas desconocidas. Si publicas el build como archivos estáticos, configura el servidor para que las rutas del frontend que no sean archivos sirvan `index.html`.

Ejecuta `pnpm lint` y `pnpm build` para validar cambios.
