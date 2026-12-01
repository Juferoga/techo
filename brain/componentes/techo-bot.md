---
diataxis: reference
verificado: 2026-12-01
---

# techo-bot

Bot de Telegram en Python: vincula un chat con una cuenta, consulta el saldo, abre solicitudes con fotos y entrega avisos.

Ruta `integrations/techo-bot`, categoría `integracion`, puerto 8301.

## Depende de

Postgres (esquema `bot`, migrado por [[techo-db]]), [[techo-portal-api]] con `X-Api-Key`, la API S3 para subir fotos y Telegram en modo real.

## Cómo se corre y se prueba

- Con el stack: [[techo-dev]], perfiles `integrations` y `apis`. Sin `TELEGRAM_TOKEN` arranca en modo falso, solo con `APP_ENV` `local` o `dev`.
- Imagen: `docker build -t techo/bot:dev .`
- Pruebas: `docker build --target test .`. Las del repositorio contra Postgres se omiten sin `TEST_DB_HOST` y borran tablas: usa una base desechable.

## Límites conocidos

- No se ha probado contra Telegram de verdad: las pruebas usan dobles y el stack, el modo falso.
- `/fake/updates` y `/fake/outbox` no piden autenticación: el puerto no se publica fuera del equipo.
- El límite de intentos y las solicitudes a medias viven en memoria: se pierden al reiniciar y piden una sola réplica.
- Solo adjunta imágenes enviadas como foto, no como archivo.
