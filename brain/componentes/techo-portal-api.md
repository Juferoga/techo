---
diataxis: reference
verificado: 2026-12-01
---

# techo-portal-api

API del portal y del bot: autentica, autoriza por grupo y dueño y compone `contracts`, `payments`, `maintenance` y `bot`. Spring Boot, sin base.

Ruta `services/techo-portal-api`, categoría `api`, puerto 8101.

## Depende de

Los tres servicios, el bot y [[techo-java-commons]]. Arranca aunque no respondan; sus rutas devuelven 503.

## Cómo se corre y se prueba

- Con el stack: [[techo-dev]], perfil `apis`.
- Imagen: `docker build --build-context commons=../../libs/techo-java-commons -t techo/portal-api:dev .`
- Pruebas: el mismo contexto con `--target test`.

Componentes: [portal-api](../../arquitectura/c4/portal-api.md).

## Límites conocidos

- Las llamadas van en secuencia y `/home` falla completo si falta un dato principal; solo la ubicación de las solicitudes se degrada.
- Con varios grupos, las listas leen hasta 20 páginas de 100 por filtro; con más responde 502.
- `alb-oidc` solo se probó con llaves propias y no admite regiones GovCloud.
- Los tiempos de espera y del Circuit Breaker no se midieron con carga.
