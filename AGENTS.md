# AGENTS.md — Reglas de Commits y Git

## Formato de commits (Conventional Commits)
- Usa siempre el formato: `<tipo>(<alcance opcional>): <descripción breve en presente e imperativo>`
- Tipos permitidos:
  - `feat`: nueva funcionalidad para el usuario
  - `fix`: corrección de errores
  - `chore`: tareas de mantenimiento, configuración o dependencias sin cambiar lógica de negocio
  - `docs`: cambios solo en documentación
  - `refactor`: cambios de código que no corrigen bugs ni agregan funcionalidades
  - `test`: agregar o corregir pruebas unitarias o de integración
  - `style`: formato, espacios, comillas o reglas de lint sin cambiar comportamiento
- Escribe la descripción en minúsculas, sin punto final y de máximo 72 caracteres.
- Incluye un cuerpo (`body`) solo cuando haga falta explicar el **porqué** del cambio (no el qué ya se ve en el diff).
- Si hay un cambio incompatible (`breaking change`), indícalo con `!` tras el tipo/alcance (ej. `feat!: cambiar esquema de respuesta`) o en el pie del commit (`BREAKING CHANGE: ...`).

## Atomicidad y alcance
- Haz commits pequeños y atómicos: un commit por cambio lógico o tarea concreta.
- No mezcles cambios no relacionados (por ejemplo, un `refactor` grande junto con un `feat`) en el mismo commit.
- Verifica que el código compile y pase las pruebas antes de dar por listo un commit.

## Límites y archivos prohibidos
- **Nunca** hagas commit de secretos, tokens, claves API ni archivos `.env` con credenciales reales.
- **Nunca** hagas commit de artefactos generados (`dist/`, `build/`), dependencias (`node_modules/`) ni archivos temporales, salvo que el repositorio lo exija explícitamente.
- No modifiques archivos de configuración globales o lockfiles sin que la tarea lo requiera.
- No ejecutes `git push --force` ni reescribas historial compartido salvo instrucción explícita.

## Flujo de ramas y PRs
- Trabaja siempre en una rama nueva creada a partir de la rama principal (`main` o `develop`), nunca directamente sobre la rama protegida.
- Nombra las ramas de forma descriptiva, por ejemplo: `feat/login-jwt` o `fix/carrito-descuento`.
- Mantén los commits limpios para facilitar el *squash merge* o la revisión en Pull Request.

## Protocolo de automatización de commits

Antes de realizar cualquier commit:

1. Identifica la rama actual mediante `git branch --show-current`.
2. Ejecuta `git status --short`.
3. Analiza los cambios mediante `git diff` y `git diff --cached`.
4. Revisa los archivos nuevos que todavía no están bajo seguimiento.
5. Agrupa los cambios según su propósito y responsabilidad.
6. Ejecuta las validaciones correspondientes a los módulos afectados.
7. Crea o actualiza el registro del prompt correspondiente a la tarea.
8. Genera un mensaje siguiendo Conventional Commits.
9. Presenta los archivos, el registro del prompt, las validaciones y el mensaje propuesto.
10. Espera la aprobación explícita del desarrollador.
11. Ejecuta `git add` únicamente sobre los archivos autorizados, incluyendo el registro del prompt.
12. Verifica nuevamente los cambios preparados mediante `git diff --cached`.
13. Ejecuta `git commit`.
14. Informa el resultado y el identificador del commit generado.

## Validaciones por módulo

### Frontend — React y Vite

Cuando existan cambios en `frontend/`, ejecuta desde dicha carpeta:

- `pnpm lint`
- `pnpm build`

### Backend — FastAPI y Python

Cuando existan cambios en `backend/`, utiliza el entorno virtual del proyecto y ejecuta:

- `python -m compileall app`
- `python -m pytest`, si existen pruebas configuradas.

Si todavía no existen pruebas, informa esta limitación.

### Documentación

Cuando los cambios afecten únicamente a documentación, no es necesario ejecutar las validaciones del frontend ni del backend.

## Reglas condicionales

- Si no existen cambios, finaliza el proceso.
- Si existen cambios no relacionados, propone commits independientes.
- Si alguna validación falla, detén el proceso e informa el error.
- Si detectas credenciales o información sensible, bloquea el commit.
- Si existen cambios previamente preparados por el desarrollador, respétalos y solicita autorización antes de modificarlos.
- Si estás en una rama protegida, solicita autorización para crear una rama nueva.
- Si el desarrollador rechaza el commit, no lo ejecutes.
- Si el contenido cambia después de la aprobación, solicita una nueva autorización.

## Supervisión humana

- No ejecutes `git add .` indiscriminadamente.
- No ejecutes `git push`, `git merge`, `git reset` ni `git rebase` sin autorización explícita.
- No utilices `--no-verify` para evitar validaciones.
- No corrijas errores ajenos a la tarea sin autorización.
- El desarrollador tiene la decisión final sobre los cambios y commits.

## Idioma

Los mensajes de commit deben escribirse en español, utilizando verbos en imperativo y respetando Conventional Commits.

## Registro obligatorio de prompts

- Registra todos los prompts utilizados para realizar tareas relacionadas con el proyecto.
- Almacena los registros en `docs/prompts/history/`.
- Conserva el prompt original del desarrollador sin modificarlo.
- Registra los prompts de seguimiento cuando modifiquen las instrucciones o el alcance de la tarea.
- Utiliza un archivo .md por tarea.
- Nombra los archivos siguiendo el formato `dia-mes-año-nombre-tarea.md`.
- Incluye el archivo de registro de la tarea en el mismo commit que los cambios asociados. Si la tarea requiere varios commits, incluye el registro una sola vez, en el último de la tarea.

Cada registro debe incluir:

- Fecha.
- Rama de trabajo.
- Problema.
- Objetivo.
- Prompt original sin modificaciones.
- Solución implementada.
- Archivos afectados.
- Validaciones realizadas.
- Resultado obtenido.
- Aprobaciones del desarrollador.
- Commits realizados (si existen).

### Condiciones

- Si una tarea falla, registra el error y su causa.
- Si una tarea es rechazada, registra el motivo cuando el desarrollador lo proporcione.
- Si el prompt contiene información sensible, reemplázala por `[REDACTADO]`.
- No inventes prompts, resultados, fechas ni aprobaciones.
- No sobrescribas registros anteriores.
- No realices commits de los registros sin autorización.
- No consideres una tarea finalizada hasta completar su registro.
- No crees registros nuevos para operaciones automaticas de modificacion o guardado de registro de prompts
- No modifiques registros si la operacion es unicamente realizar un git push

### Finalización del registro de prompts

- Cada commit debe incluir el registro del prompt correspondiente a los cambios que contiene.
- Si una tarea requiere múltiples commits, incluye y actualiza el mismo registro progresivamente en cada commit.
- Registra la aprobación del desarrollador antes de preparar y ejecutar el commit.
- No es obligatorio registrar el identificador del propio commit.
- Informa los identificadores de los commits mediante la respuesta al desarrollador.
- No modifiques el registro después del último commit únicamente para añadir identificadores o aprobaciones.
- Al finalizar, ejecuta `git status --short` e informa si existen cambios pendientes.

## Gestión de dependencias

- Utiliza exclusivamente pnpm como gestor de paquetes del frontend.
- No utilices npm ni yarn para instalar dependencias.
- Mantén pnpm-lock.yaml bajo seguimiento de Git.
- No generes package-lock.json ni yarn.lock.
- Utiliza el entorno virtual del backend para gestionar las dependencias de Python.
- Actualiza requirements.txt cuando se modifiquen las dependencias del backend.