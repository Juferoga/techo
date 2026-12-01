---
diataxis: reference
verificado: 2026-12-01
---

# techo-maintenance

Servicio de solicitudes de mantenimiento y sus fotos, con Spring Boot.

Ruta `services/techo-maintenance`, categoría `servicio`, puerto 8203.

## Depende de

Postgres (esquema `maintenance`, migrado por [[techo-db]]), `contracts`, la API S3, la cola de notificaciones o SNS y [[techo-java-commons]].

## Cómo se corre y se prueba

- Con el stack: [[techo-dev]], perfil `services`.
- Imagen: `docker build --build-context commons=../../libs/techo-java-commons -t techo/maintenance:dev .`
- Pruebas: el mismo contexto con `--target test`.

Confirmar una foto exige la solicitud y quien la creó ([ADR 0012](../../arquitectura/adr/0012-confirmacion-de-adjuntos-ligada-a-solicitud-y-creador.md)). Observabilidad: [api.md](../../contratos/api.md), Observabilidad común. Componentes: [maintenance](../../arquitectura/c4/maintenance.md).

## Límites conocidos

- Las pruebas usan H2 y no comprueban el mapeo contra el esquema real.
- No limita el tamaño ni revisa el contenido de las fotos.
- La URL prefirmada de carga sirve 15 minutos y puede reemplazar una foto ya confirmada.
- No sabe si quien llama puede ver la solicitud: eso lo comprueban las APIs.
- `GET /health` no consulta la base ni las dependencias.
- El publicador de SNS solo se probó con un doble. AWS no se ha probado.
