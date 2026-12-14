# README principal e índice de documentación

- Fecha: 14-12-2026
- Rama: `docs/root-readme`
- Problema: el README raíz reunía instrucciones de inicialización y configuración, y las guías de backend y frontend necesitaban un índice de funcionalidades enlazado con el estado actual del proyecto.
- Objetivo: convertir el README raíz en una presentación e índice de documentación, actualizar las guías técnica y verificar sus enlaces relativos.

## Prompt original del desarrollador

```text
Crea la rama `docs/root-readme` desde main actualizado.

Modifica el README.md raíz de PlusBar Online para que funcione como presentación general e índice de documentación del proyecto.

Incluye una descripción breve, tecnologías utilizadas, las cinco historias de usuario, integrantes y enlaces relativos a:

- backend/README.md
- frontend/README.md
- docs/e2e.md

Verifica que los enlaces funcionen y que la documentación del backend y frontend esté actualizada según la implementación real.

No dupliques las instrucciones de instalación en el README raíz.

No modifiques código funcional ni agregues nuevas dependencias.

Respeta AGENTS.md y registra el prompt. Solicita autorización antes de crear el commit:

`docs: actualiza README principal y enlaces de documentación`

No realices push ni merge sin autorización.
```

## Seguimiento del desarrollador

```text
continua, comprueba el readme raiz y de backend
```

```text
Quita la seccion de integrantes, añade la seccion de tecnologias usadas
```

```text
Añade las intrucciones al readme raiz para que te guie al readme de backend y frontend
```

## Solución implementada

- Se reemplazó el README raíz por una presentación del producto, tecnologías usadas, HU01–HU05 e indicaciones para seguir las guías de backend y frontend; no incluye una sección de integrantes.
- Se añadieron a los README de backend y frontend resúmenes de las funcionalidades implementadas y enlaces a sus guías por historia.
- Se trasladó la explicación del seed al README del backend y se corrigió la referencia antigua de Gemini para apuntar a la guía HU05.
- No se modificó código funcional ni se agregaron dependencias.

## Archivos afectados

- `README.md`
- `backend/README.md`
- `frontend/README.md`
- `docs/prompts/history/14-12-2026-actualiza-readme-principal.md`

## Validaciones realizadas

- Confirmada la rama desde `origin/main` actualizado a `c0d974fdd866b78ddc2e0b01ff61736ce3ddeefa`.
- Enlaces Markdown relativos comprobados en `README.md`, `backend/README.md` y `frontend/README.md`: todos resuelven a archivos existentes.
- `git diff --check`: correcto.
- Validaciones de backend y frontend no aplican porque los cambios son solo documentación.

## Resultado y aprobaciones

- Los tres README describen las funcionalidades observadas en el código y sus guías vinculadas.
- Aprobación del commit pendiente. Mensaje propuesto: `docs: actualiza README principal y enlaces de documentación`.
- No se realizaron commits, push ni merge.
