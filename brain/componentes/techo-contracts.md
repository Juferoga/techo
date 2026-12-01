---
diataxis: reference
verificado: 2026-12-01
---

# techo-contracts

Servicio de edificios, unidades, contratos, documentos y tasas de IPC, con Quarkus. Emite `lease.created`.

Ruta `services/techo-contracts`, categoría `servicio`, puerto 8201.

## Depende de

Postgres (esquema `contracts`, migrado por [[techo-db]]), la cola de notificaciones o SNS, la API S3 y [[techo-java-commons]].

## Cómo se corre y se prueba

- Con el stack: [[techo-dev]], perfil `services`.
- Imagen: `docker build --build-context commons=../../libs/techo-java-commons -t techo/contracts:dev .`
- Pruebas: el mismo contexto con `--target test`.

Registro por petición, rutas desconocidas y contadores del outbox: [api.md](../../contratos/api.md), Observabilidad común. Componentes: [contracts](../../arquitectura/c4/contracts.md).

## Límites conocidos

- Las pruebas usan repositorios en memoria y no ejercitan las consultas JPA.
- No autoriza por rol: no se debe publicar por la entrada.
- Al registrar una foto o un documento comprueba la llave entregada, no que el archivo se haya cargado. La firma no limita el tamaño.
- El outbox reintenta sin límite ni espera creciente y no borra lo publicado.
- Solo hay una estrategia de incremento, la del IPC. No se registran incrementos a futuro.
- `SnsPublisher` solo se probó con dobles. AWS no se ha probado.
