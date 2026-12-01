---
diataxis: reference
verificado: 2026-12-01
---

# techo-db

Migraciones de Postgres de los esquemas `contracts`, `payments`, `maintenance`, `bot` y `notifications`, con Flyway y reversas propias.

Ruta `data/techo-db`, categoría `database`. En Compose es la tarea `migrations`, que no escucha ningún puerto.

## Depende de

Postgres con la base, los roles y los esquemas vacíos, que crea el arranque de [[techo-dev]]. Corre como `techo_owner`.

## Cómo se corre y se prueba

- En el stack la ejecuta [[techo-dev]] antes de los servicios con base. A mano, el README muestra cómo construir la imagen, migrar y usar `rollback`.
- Pruebas sin base: `docker build --target test .`.
- Integración con un Postgres desechable, a mano: `python3 -B -m tests.integration`. No corre en el CI.

## Límites conocidos

- Las reversas borran tablas con sus datos y no piden confirmación.
- No se deben correr `rollback` y `migrate` a la vez; una reversa espera las transacciones abiertas.
- No inserta datos: sin tasas de IPC ni de mora registradas no hay incremento ni interés.
- No se probó contra RDS.
