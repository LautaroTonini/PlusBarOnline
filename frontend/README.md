# Frontend de PlusBar Online

Desde `frontend/`, instala las dependencias con pnpm e inicia Vite.

```powershell
pnpm install
pnpm dev --strictPort
```

Abre [PlusBar Online](http://localhost:5173). La pantalla inicial comprueba el estado de `/api/health` y muestra si puede comunicarse con el backend. Inicia FastAPI siguiendo la [guía del backend](../backend/README.md).

El frontend usa `http://127.0.0.1:8000` por defecto. Para usar otra URL, copia `.env.example` a `.env` y ajusta `VITE_API_URL` antes de iniciar Vite o generar el build. Si cambia el origen desde el que se sirve el frontend, actualiza `CORS_ORIGINS` en el backend.

React Router ofrece `/registro`, `/ingresar`, `/cuenta` y `/cuenta/direcciones`. Para probar el flujo completo localmente, aplica las migraciones del backend, configura `APP_ENVIRONMENT=development` y asigna una clave a `JWT_SECRET_KEY`. Si publicás el build como archivos estáticos, configurá el servidor para que las rutas del frontend que no sean archivos sirvan `index.html`.

El JWT se conserva en memoria mientras la aplicación está abierta. Al cerrar sesión o recargar la aplicación, el navegador descarta el acceso local. El token del servidor vence según `JWT_ACCESS_TOKEN_MINUTES`. Si el backend devuelve `401` en una solicitud autenticada, la aplicación vuelve al inicio de sesión y muestra un aviso. [Gestión de sesiones de OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

Ejecutá `pnpm lint`, `pnpm test` y `pnpm build` para validar cambios.
