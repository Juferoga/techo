---
diataxis: reference
verificado: 2026-12-01
---

# techo-dev

Levanta con Docker Compose, en el proyecto `techo`, la infraestructura y los servicios, APIs, fronts, integraciones y funciones construidos.

Ruta `tools/techo-dev`, categoría `tools`, flujo trunk.

## Qué levanta y dónde

El núcleo es Caddy, Postgres, SeaweedFS (`s3`), ElasticMQ (`queue`), Authelia, lldap y Mailpit; los perfiles son `apps`, `apis`, `services`, `integrations` (`bot`, `notifications`, `receipts` en el 8402 y `reminders` en el 8401) y `tools` (Grafana, Prometheus, Loki y Alloy). La entrada es el puerto 8443 y todo se publica en `127.0.0.1`; ver [puertos.md](../../contratos/puertos.md).

## Cómo se corre y se prueba

Depende de las demás carpetas del workspace y de la marca. Desde la raíz:

1. `tools/techo-dev/bin/techo-stack init`
2. `tools/techo-dev/bin/techo-stack up --profile apps --profile apis --profile services --profile integrations --profile tools`
3. `tools/techo-dev/bin/techo-stack demo load`, para los datos falsos de los tableros de negocio de Grafana
4. `tools/techo-dev/bin/techo-stack smoke`

Sus pruebas: `docker build --target test .`. Para otro equipo, ver [[Docker-Remoto]].

## Límites conocidos

- La saga del recibo termina en local, pero `reminders` solo corre cuando alguien llama a `POST /invoke`.
- Los tableros de ocupación, mora y mantenimiento consultan Postgres como `grafana_reader` y salen vacíos sin `demo load`; el grupo `grafana` de `smoke` falla si faltan los datos.
- `grafana_reader` lee todas las tablas de los cinco esquemas de servicio, más de lo que usan los tableros.
- `smoke` recorre el sistema por HTTP, sin navegador real. Genera cobros y evalúa mora para todos los contratos, y deja datos de prueba.
- ElasticMQ no aplica la retención de las colas.
- Un volumen de Postgres anterior a un cambio de esquemas obliga a `down -v`, que borra los datos.
- Las APIs y el modo falso del bot confían en la red: sus puertos no se publican fuera del equipo.
- Calcula unos 2 GiB libres para el stack levantado (1963 MiB medidos con todo arriba), según una sola medición; construir pide más.
