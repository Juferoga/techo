---
diataxis: reference
verificado: 2026-12-01
---

# techo-reminders

Función Lambda en Python que consulta cuentas próximas a vencer y publica recordatorios de pago.

Ruta `functions/techo-reminders`, categoría `lambda`, puerto local 8401.

## Depende de

[[techo-payments]] para consultar cuentas por vencer y la cola de notificaciones (SQS en local o SNS en AWS).

## Cómo se corre y se prueba

- Con el stack: [[techo-dev]], perfil `integrations`. Nada lo programa: cada `POST /invoke` en el puerto 8401 lo ejecuta, y `smoke` lo llama una vez.
- Imagen: `docker build -t techo/reminders:dev .`
- Pruebas: `docker build --target test .`

## Límites conocidos

- En local corre como servidor HTTP (`/health`, `/metrics` y `/invoke`) y publica en la cola de notificaciones; `smoke` comprueba que llega el correo del recordatorio.
- En Compose no depende de `payments`: sin él no puede consultar las cuentas. Con SNS solo se probó con dobles.
- No se ha desplegado ni disparado desde EventBridge en AWS.
