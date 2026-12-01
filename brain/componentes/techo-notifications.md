---
diataxis: reference
verificado: 2026-12-01
---

# techo-notifications

Consume la cola de notificaciones y avisa por correo y por el bot. Node y Express.

Ruta `integrations/techo-notifications`, categoría `integracion`, puerto 8302. Por HTTP solo ofrece salud y métricas.

## Depende de

La cola con su DLQ, Postgres (esquema `notifications`, migrado por [[techo-db]]), lldap, un servidor SMTP y [[techo-bot]].

## Cómo se corre y se prueba

- Con el stack: [[techo-dev]], perfil `integrations`.
- Imagen: `docker build -t techo/notifications:dev .`
- Pruebas: `docker build --target test .`

## Límites conocidos

- La entrega es al menos una vez: un aviso se puede repetir si falla la marca después del envío, si se pierde la respuesta o con varias instancias.
- Una dependencia caída unos 5 minutos lleva sus mensajes a la DLQ; hay que devolverlos a mano.
- Nada depura `processed_events`.
- `receipt.ready` llega cuando `receipts` termina el recibo y `rent.reminder-due` solo cuando alguien invoca a `reminders`; `smoke` comprueba el correo de los dos.
- Solo se probó con Mailpit y el bot falso. Amazon SES y Telegram real no se han probado.
