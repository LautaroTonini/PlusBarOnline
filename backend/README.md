# Backend de PlusBar Online

Desde `backend/`, instala las dependencias en el entorno virtual y copia el archivo de ejemplo.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Para conectar MySQL, crea el esquema y un usuario con acceso a ese esquema. Completa los campos `MYSQL_*` en `backend/.env` con los datos de esa instancia. Las variables de entorno tienen prioridad sobre el archivo local.

- [Estado del proceso](http://127.0.0.1:8000/api/health) devuelve `200` aunque MySQL esté apagado.
- [Estado de MySQL](http://127.0.0.1:8000/api/v1/health) ejecuta `SELECT 1` y devuelve `200` si obtiene conexión o `503` si la base no está disponible.
- [Documentación interactiva](http://127.0.0.1:8000/docs) describe las rutas de la API.

Para servir el frontend desde otro origen, ajusta `CORS_ORIGINS` con una lista JSON de los orígenes exactos permitidos, con esquema y puerto cuando corresponda.
