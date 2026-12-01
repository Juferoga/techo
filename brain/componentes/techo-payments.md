---
diataxis: reference
verificado: 2026-12-01
---

# techo-payments

Servicio de cuentas de cobro, pagos simulados, mora y recibos, con NestJS.

Ruta `services/techo-payments`, categoría `servicio`, puerto 8202.

## Depende de

Postgres (esquema `payments`, migrado por [[techo-db]]), las tres colas, `contracts` para generar cuentas y la API S3 para firmar descargas.

## Cómo se corre y se prueba

- Con el stack: [[techo-dev]], perfil `services`.
- Imagen: `docker build -t techo/payments:dev .`
- Pruebas: `docker build --target test .`

La mora va por tramos entre abonos ([ADR 0011](../../arquitectura/adr/0011-interes-de-mora-por-tramos.md)). Observabilidad: [api.md](../../contratos/api.md), Observabilidad común. Componentes: [payments](../../arquitectura/c4/payments.md).

## Límites conocidos

- El recibo pasa de `REQUESTED` a `READY` solo si `receipts` está levantada; sin ella se queda en `REQUESTED` y no sale `receipt.ready`.
- Las pruebas usan dobles que no ejecutan SQL.
- La conexión con Postgres no configura TLS.
- Los pagos de un mismo año se registran de uno en uno, por el consecutivo del recibo.
- La mora solo se evalúa cuando alguien lo pide, y una cuenta pagada no se vuelve a evaluar.
- El outbox reintenta sin límite y no borra lo publicado; el reintento automático del recibo no espera.
- Los pagos son simulados. AWS no se ha probado.
