---
diataxis: reference
verificado: 2026-12-01
---

# techo-web

Portal en React para inquilinos, propietarios y técnicos, servido por nginx sin privilegios.

Ruta `apps/techo-web`, categoría `frontend`, puerto 4101.

## Depende de

[[techo-portal-api]] por `/api/*` en su mismo origen, que enruta la entrada; la API S3 para las fotos, y la marca como contexto `brand`.

## Cómo se corre y se prueba

- Con el stack: [[techo-dev]], perfiles `apps` y `apis`.
- Imagen: `docker build --build-context brand=../../.ud-manual-marca -t techo/web:dev .`
- Pruebas: el mismo contexto con `--target test`.

## Límites conocidos

- No se ha probado en un navegador real: las pruebas usan jsdom con un doble de la API y del almacenamiento, y `smoke` entra por HTTP.
- Solo, su nginx responde 404 en `/api/*`: necesita una entrada.
- Sin `S3_PUBLIC_ENDPOINT` el navegador bloquea las fotos; el almacenamiento además debe permitir `PUT` por CORS.
- El recibo se consulta cada 3 segundos, hasta 10 veces. Con `receipts` levantada el recibo llega a `READY` en local; sin ella nunca queda listo.
- El menú sale de los grupos, pero quien autoriza es la API. Ver [[Identidad-Visual]].
