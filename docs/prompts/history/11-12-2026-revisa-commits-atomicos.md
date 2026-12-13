# Registro de prompt — revisión de commits atómicos

## Información general

- Fecha del registro: 11-12-2026.
- Rama de trabajo: `chore/project-setup`.
- Herramienta: Codex.
- Estado: revisión completada y dos commits creados.

## Problema

El repositorio tiene cambios de documentación, archivos iniciales sin seguimiento y nuevas reglas para registrar prompts.

## Objetivo

Repetir la revisión, validar los cambios actuales, proponer commits atómicos y registrar las instrucciones de la tarea.

## Prompt original

```text
## Problema

El repositorio contiene archivos y configuraciones iniciales que todavía no están bajo seguimiento de Git.

## Objetivo

Organizar los cambios existentes en commits atómicos utilizando Conventional Commits y respetando AGENTS.md.

## Instrucciones

1. Lee AGENTS.md.
2. Verifica la rama actual.
3. Analiza los archivos sin seguimiento y su contenido.
4. Comprueba que .gitignore excluya los archivos correctamente.
5. Clasifica los cambios según su responsabilidad.
6. Ejecuta las validaciones correspondientes a cada módulo.
7. Solicita mi aprobación antes de realizar cada commit.

## Condiciones

- Si estás en main, detén el proceso.
- Si detectas credenciales, bloquea el commit.
- Si existen cambios independientes, sepáralos.
- Si una validación falla, informa el error y detén el proceso.
- No modifiques el código existente sin autorización.
- No ejecutes push ni merge.

## Resultado esperado

Presenta los archivos, las validaciones y los mensajes propuestos para cada commit. Espera mi autorización antes de ejecutarlos.
```

## Prompt de seguimiento

```text
Vuelve a realizar el prompt anterior respetando el nuevo agents.md, recuerda registrar el prompt
```

## Seguimiento para corregir la validación

Ante la solicitud de autorización para quitar los espacios finales de las tres líneas indicadas y crear ambos commits si la validación pasaba, el desarrollador respondió:

```text
Si.
```

## Solución implementada

Se revisaron el árbol de trabajo, el índice, los archivos nuevos y las reglas de exclusión. Se comprobó que la plantilla Smart Commit conserva su contenido al cambiar de ubicación. Se creó este registro conforme a las reglas actualizadas.

## Archivos afectados

| Propuesta | Archivos |
|---|---|
| `docs(prompts): documenta el registro de prompts` | `AGENTS.md`, `docs/prompts/templates/prompt-log.md` |
| `docs(prompts): mueve la plantilla de smart commit` | `docs/prompts/smart-commit.md` → `docs/prompts/templates/smart-commit.md` |
| Registro de esta tarea | `docs/prompts/history/11-12-2026-revisa-commits-atomicos.md` |

`DELIVERY_REPORT.md` está vacío y `frontend/package-lock.json` no declara paquetes. Ambos siguen fuera de las propuestas.

## Validaciones realizadas

- `git diff --check` y `git diff --cached --check` pasaron durante la revisión inicial. En ese momento, la plantilla nueva aún estaba sin seguimiento y quedó fuera de ambas comprobaciones.
- Después de preparar el primer commit, `git diff --cached --check` detectó espacios al final de las líneas 5, 7 y 11 de `docs/prompts/templates/prompt-log.md`.
- Tras quitar los espacios finales autorizados, `git diff --cached --check` pasó para ambos commits. Git verificó el traslado de Smart Commit como un renombre con coincidencia del 100 %.
- `pnpm lint` y `pnpm build` pasaron en el frontend.
- El backend no presenta cambios.
- La revisión de los archivos candidatos no encontró credenciales.
- Git excluye `.env`, los entornos virtuales, `__pycache__`, `frontend/node_modules` y `frontend/dist`. Las reglas dejan visibles `.env.production`, `.env.local` en la raíz y en `backend/`, `.pytest_cache/` y `frontend/build/`.

## Resultado obtenido

El primer intento se detuvo al detectar espacios finales en la plantilla del registro. Después de corregir las tres líneas autorizadas se crearon los dos commits. El índice quedó vacío y este registro sigue sin seguimiento.

## Aprobaciones del desarrollador

El desarrollador aprobó los dos commits propuestos con el mensaje «ambos». Luego autorizó la corrección de los espacios finales y la creación de los dos commits tras validar el contenido corregido.

## Commits realizados

- `77860df` — `docs(prompts): documenta el registro de prompts`
- `a496703` — `docs(prompts): mueve la plantilla de smart commit`

## Seguimiento para publicar la rama

```text
Realiza un git push
```

El 11-12-2026, el desarrollador autorizó el push con este mensaje. Se ejecutó `git push --set-upstream origin chore/project-setup` para publicar la rama. Git confirmó la creación de `origin/chore/project-setup` y se verificó que ambas referencias apuntan a `a496703`. Los archivos sin seguimiento quedaron en el árbol de trabajo.
