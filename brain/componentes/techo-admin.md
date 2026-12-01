---
diataxis: reference
verificado: 2026-12-01
---

# techo-admin

Consola de administración en Angular, servida por nginx sin privilegios.

Ruta `apps/techo-admin`, categoría `frontend`, puerto 4102.

## Depende de

[[techo-admin-api]] por `/api/*` en su mismo origen, que enruta la entrada; la API S3 para fotos y documentos, y la marca como contexto `brand`.

## Cómo se corre y se prueba

- Con el stack: [[techo-dev]], perfiles `apps` y `apis`.
- Imagen: `docker build --build-context brand=../../.ud-manual-marca -t techo/admin:dev .`
- Pruebas: el mismo contexto con `--target test`. Comprueban además la configuración de nginx.

## Límites conocidos

- No se ha probado en un navegador real: Jest usa un doble de la API en memoria que no reemplaza al servicio.
- La cobertura mide solo el TypeScript, no las plantillas HTML.
- Solo, su nginx responde 404 en `/api/*` y la consola se queda en el error al comprobar la sesión.
- Sin `S3_PUBLIC_ENDPOINT` no se ven las fotos ni se suben archivos.
- Pagina de a 100 elementos como máximo. Ver [[Identidad-Visual]].
