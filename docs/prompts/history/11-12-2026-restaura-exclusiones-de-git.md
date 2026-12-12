# Registro de prompt — restauración de exclusiones de Git

## Información general

- Fecha: 11-12-2026.
- Rama de trabajo: `chore/project-setup`.
- Estado: exclusiones restauradas y verificadas, commit pendiente de aprobación.

## Problema

La modificación de `.gitignore` dejó visibles para Git los archivos `.env` y los artefactos de Python, y quitó la regla general para entornos virtuales.

## Objetivo

Restaurar las cuatro exclusiones solicitadas junto con las reglas nuevas del proyecto.

## Prompt original

```text
Si y restaura las exclusiones
```

## Solución implementada

Se restauraron `.env`, `.venv/`, `__pycache__/` y `*.pyc` en `.gitignore`.

## Archivos afectados

- `.gitignore`
- `docs/prompts/history/11-12-2026-restaura-exclusiones-de-git.md`

## Validaciones realizadas

- `git diff --check` pasó.
- `git check-ignore` confirmó las cuatro exclusiones restauradas y las exclusiones de las variantes de `.env`, las cachés de pruebas, las dependencias y los artefactos del frontend.
- `.env.example` sigue disponible para seguimiento en la raíz y en ambos módulos.

## Resultado obtenido

Los archivos `.pyc` dejaron de aparecer entre los archivos sin seguimiento. Se propone `chore(git): actualiza las exclusiones del repositorio` para `.gitignore` y este registro.

## Aprobaciones del desarrollador

El desarrollador aprobó los dos commits de la revisión anterior y autorizó restaurar las exclusiones. El commit de `.gitignore` y este registro queda pendiente de aprobación.

## Commits realizados

- `bfac9c1` — `docs(prompts): incluye el registro en los commits`
- `a489c88` — `refactor(backend): mueve la aplicación a backend/app`
