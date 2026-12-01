---
diataxis: reference
verificado: 2026-12-01
---

# techo-admin-api

API de la consola: exige el grupo `admins`, reenvía a los servicios, arma el resumen y consulta usuarios en lldap. Quarkus, sin base.

Ruta `services/techo-admin-api`, categoría `api`, puerto 8102.

## Depende de

`contracts`, `payments`, `maintenance`, lldap y [[techo-java-commons]].

## Cómo se corre y se prueba

- Con el stack: [[techo-dev]], perfil `apis`.
- Imagen: `docker build --build-context commons=../../libs/techo-java-commons -t techo/admin-api:dev .`
- Pruebas: el mismo contexto con `--target test`.

Al asignar un técnico comprueba en lldap que exista y sea del grupo `tecnicos`; si no, 422 `TECHNICIAN_NOT_VALID`. Observabilidad: [api.md](../../contratos/api.md), Observabilidad común. Componentes: [admin-api](../../arquitectura/c4/admin-api.md).

## Límites conocidos

- Casi todo es reenvío: salvo la asignación de técnicos, no reescribe cuerpos y las reglas de negocio son de cada servicio.
- Un cuerpo de más de 256 KB recibe 413 sin dejar la línea de registro.
- `GET /users` pide la lista completa a lldap, la pagina en memoria e incluye la cuenta de administración.
- El resumen falla entero si falla una dependencia, y con más de 100 páginas de cuentas en mora responde 502.
- La prueba del OpenAPI compara rutas y filtros, no los esquemas de los cuerpos.
- `alb-oidc` solo se probó con llaves y tokens propios y no admite direcciones de GovCloud.
