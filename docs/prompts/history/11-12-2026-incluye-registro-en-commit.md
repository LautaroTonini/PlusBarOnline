# Registro de prompt — inclusión del registro en el commit

## Información general

- Fecha: 11-12-2026.
- Rama de trabajo: `chore/project-setup`.
- Estado: actualización de documentación completada en el árbol de trabajo.

## Problema

Las reglas exigían registrar cada tarea, pero no indicaban en qué commit incluir el archivo de registro.

## Objetivo

Incluir el registro de cada tarea en el commit de los cambios asociados y presentarlo para aprobación.

## Prompt original

```text
Añade a tu agents.md el incluir en el commit el archivo de registro
```

## Solución implementada

Se actualizó el protocolo de `AGENTS.md` para presentar el registro entre los archivos propuestos. Cuando la tarea se divide en varios commits, el registro se incluye una sola vez, en el último.

## Archivos afectados

- `AGENTS.md`
- `docs/prompts/history/11-12-2026-incluye-registro-en-commit.md`

## Validaciones realizadas

Se comprobó la ausencia de errores de espacios en ambos archivos. La tarea afecta solo a documentación.

## Resultado obtenido

La regla y su registro quedaron incorporados al árbol de trabajo.

## Aprobaciones del desarrollador

El desarrollador solicitó actualizar `AGENTS.md`. La creación de un commit queda sujeta a aprobación explícita.

## Commits realizados

Ninguno.
