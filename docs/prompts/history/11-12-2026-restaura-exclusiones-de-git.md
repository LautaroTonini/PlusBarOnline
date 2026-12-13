# Registro de prompt — restauración de exclusiones de Git

## Información general

- Fecha: 11-12-2026.
- Rama de trabajo: `chore/project-setup`.
- Estado: exclusiones restauradas, verificadas y registradas en un commit.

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

Los archivos `.pyc` dejaron de aparecer entre los archivos sin seguimiento. El commit de exclusiones incluyó `.gitignore` y este registro. La verificación final del diff preparado pasó.

## Aprobaciones del desarrollador

El desarrollador aprobó los dos commits de la revisión anterior y autorizó restaurar las exclusiones. Luego aprobó el commit de `.gitignore` y este registro.

## Commits realizados

- `bfac9c1` — `docs(prompts): incluye el registro en los commits`
- `a489c88` — `refactor(backend): mueve la aplicación a backend/app`
- `fb67594` — `chore(git): actualiza las exclusiones del repositorio`

## Seguimiento para publicar los commits

```text
realiza el git push
```

El desarrollador autorizó el push con este mensaje. El 11-12-2026 se publicaron los tres commits mediante `git push origin chore/project-setup`. Se verificó que la rama local y la remota apuntan a `fb67594`, sin commits pendientes entre ellas.
