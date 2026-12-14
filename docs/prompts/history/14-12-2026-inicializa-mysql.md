# Inicialización de MySQL

- Fecha: 14-12-2026
- Rama: `feat/inicializa-mysql`, desde `test/integration`.

## Prompt original

```markdown
## Problema

Actualmente, PlusBar Online requiere crear manualmente la base de datos MySQL antes de ejecutar las migraciones.

## Objetivo

Implementar un script de inicialización que permita crear automáticamente la base de datos y todas sus tablas desde cero.

## Instrucciones

- Lee AGENTS.md.
- Analiza los modelos de SQLAlchemy y las migraciones existentes de Alembic.
- Crea el archivo `backend/app/seed.py`.
- Utiliza las variables de conexión MySQL definidas en `.env`.
- Comprueba la conexión con el servidor MySQL.
- Crea automáticamente la base de datos si no existe.
- Utiliza el nombre de base de datos definido en `MYSQL_DATABASE`.
- Configura la codificación `utf8mb4`.
- Ejecuta todas las migraciones de Alembic hasta la revisión `head`.
- Comprueba que se hayan creado todas las tablas correspondientes a HU01, HU02, HU03, HU04 y HU05.
- Verifica las claves primarias, claves foráneas, índices y restricciones.
- Muestra en consola el resultado de cada operación.
- Documenta la ejecución en el README del backend.
- Agrega las pruebas correspondientes.

## Condiciones

- El script debe ser idempotente.
- No elimines ni sobrescribas bases de datos existentes.
- No elimines registros existentes.
- No cargues productos, usuarios ni otros datos ficticios.
- No utilices credenciales hardcodeadas.
- Utiliza Alembic como única fuente de creación y actualización de tablas.
- Informa claramente si el usuario MySQL no tiene permisos para crear la base de datos.
- Conserva FastAPI, SQLAlchemy y MySQL.
- Registra el prompt según AGENTS.md.
- Solicita autorización antes del commit.
- No ejecutes push ni merge.

## Resultado esperado

Ejecutar `python -m app.seed` debe ser suficiente para inicializar la base de datos completa, siempre que MySQL esté funcionando y las credenciales tengan los permisos necesarios.
```

## Problema, solución y resultado

El inicializador usa la configuración del backend, detecta si el esquema existe y lo crea con `utf8mb4` si falta. Alembic aplica las revisiones y compara el esquema con los modelos. Se comprueban además las claves primarias y la presencia de las restricciones CHECK esperadas. HU05 no agrega tablas propias.

La corrección de registro en curso permanece en su worktree. La rama de inicialización incorpora la cadena completa de migraciones, que no estaba disponible en la base del arreglo anterior.

## Archivos

- `backend/app/seed.py`, `backend/tests/test_seed.py`, `backend/README.md` y este registro.

## Validaciones

- Compilación de Python y 93 pruebas aprobadas con el entorno virtual del proyecto.
- En MySQL 8.0 temporal, ambas ejecuciones pasaron. La primera creó el esquema y la segunda reutilizó el existente. Las tablas de aplicación quedaron vacías.

## Aprobaciones y commits

La creación del worktree local fue autorizada. El commit `feat(backend): automatiza la inicialización de mysql` queda pendiente de aprobación.

## Autorización de publicación

> Haz el commit de los archivos faltantes (usa git status) y realiza los push

Commit autorizado: "feat(backend): automatiza la inicialización de mysql". Se autorizó publicar la rama.
