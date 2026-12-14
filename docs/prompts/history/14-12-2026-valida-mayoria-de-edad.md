# Validación de mayoría de edad en el registro

- Fecha: 14-12-2026
- Rama de trabajo: `feat/age-validation`

## Problema

El servicio de registro permite crear usuarios menores de 18 años.

## Objetivo

Exigir 18 años cumplidos y devolver HTTP 422 para fechas de nacimiento futuras o edades inferiores al mínimo.

## Prompt original

```markdown
## Problema

PlusBar Online permite registrar usuarios, pero todavía no verifica que sean mayores de edad.

## Objetivo

Implementar la validación de mayoría de edad durante el registro de usuarios.

## Instrucciones

- Comprueba que la rama actual sea feat/age-validation.
- Lee AGENTS.md.
- Analiza el servicio de registro existente.
- Implementa una función reutilizable para calcular la edad utilizando la fecha de nacimiento.
- Integra la validación en el servicio de registro.
- Rechaza el registro de usuarios menores de 18 años.
- Rechaza fechas de nacimiento futuras.
- Permite el registro de usuarios que cumplen 18 años en la fecha actual.
- Devuelve un mensaje de error descriptivo.
- Implementa pruebas unitarias y de integración.
- Actualiza la documentación del endpoint de registro.
- Ejecuta las validaciones correspondientes.

## Condiciones

- Respeta AGENTS.md.
- Reutiliza la arquitectura existente.
- Realiza la validación antes de almacenar el usuario.
- No almacenes la edad en la base de datos.
- No calcules la edad utilizando únicamente la diferencia entre años.
- Devuelve HTTP 422 cuando la fecha de nacimiento no cumpla los requisitos.
- No modifiques el frontend.
- No implementes todavía el inicio de sesión ni JWT.
- Registra los prompts utilizados.
- Incluye el registro correspondiente en cada commit.
- Solicita autorización antes de realizar cada commit.
- No ejecutes push ni merge.

## Resultado esperado

Un sistema de registro que impida almacenar usuarios menores de edad o con fechas de nacimiento inválidas, con pruebas automatizadas y commits atómicos.
```

## Solución implementada

Se avanzó `feat/age-validation` hasta la revisión local `904caae` de `origin/main`, que contiene el servicio de registro. La función `calculate_age` calcula años cumplidos comparando mes y día y rechaza fechas futuras. El servicio aplica el mínimo de 18 años antes de consultar el repositorio, generar el hash o guardar el usuario. La API devuelve HTTP 422 con un mensaje para `birth_date`.

El cálculo usa la fecha local del servidor. Para nacimientos del 29 de febrero, se toma el 1 de marzo en años no bisiestos. MySQL guarda la fecha de nacimiento. El endpoint sigue habilitado solo en desarrollo.

## Archivos afectados

- Cálculo de edad y servicio: `backend/app/services/age.py` y `backend/app/services/registration.py`.
- API y documentación: `backend/app/api/auth.py`, `backend/app/schemas/registration.py` y `backend/README.md`.
- Pruebas: `backend/tests/test_age.py` y `backend/tests/test_registration.py`.
- Registro: `docs/prompts/history/14-12-2026-valida-mayoria-de-edad.md`.

## Validaciones realizadas

- `python -m compileall app`, `python -m pip check` y `python -m pytest` con el entorno virtual del backend. Pasaron las 43 pruebas.
- Las pruebas unitarias cubren el cálculo de años cumplidos, fechas futuras y cumpleaños del 29 de febrero. Las de integración validan el `201` en el cumpleaños número 18 y el `422` para edades inferiores y fechas futuras, sin persistir esos usuarios.
- Una prueba con una instancia temporal de MySQL 8.0 comprobó que los rechazos no generaron filas y que el registro en el cumpleaños número 18 se guardó correctamente.
- `git diff --check` finalizó sin observaciones.

## Resultado obtenido

El registro admite a personas de 18 años cumplidos o más y rechaza fechas de nacimiento futuras.

## Aprobaciones del desarrollador

El 14-12-2026, el desarrollador autorizó el commit propuesto con la respuesta «Si».

## Commits realizados

`feat(backend): valida la mayoría de edad durante el registro`
