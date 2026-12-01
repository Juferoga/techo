# Librería Java

`co.techo:techo-java-commons:0.1.0`, Java 21, sin dependencias de Spring, Quarkus, Jakarta ni de librerías JSON en producción. Paquete base `co.techo.commons`. La usan `portal-api`, `admin-api`, `contracts` y `maintenance`; cada una escribe sus propios filtros y adaptadores.

| Paquete | Qué expone |
| --- | --- |
| `http` | `HeaderNames` (constantes de todas las cabeceras de `api.md`) y el enum `ClientKind` (`web`, `admin`, `bot`, `job`) |
| `trace` | `Traceparent` (leer, validar, generar y derivar un hijo según W3C) y `RequestContext(requestId, traceparent, tracestate, client)`, que se arma con una función de lectura de cabeceras, genera lo que falte y rechaza valores mal formados generando otros |
| `identity` | `UserIdentity(userId, email, name, groups)` leída de `Remote-*` y las constantes de grupos de `identidad.md` |
| `error` | `ProblemDetails` (RFC 9457 con `code`, `requestId` y `errors`), `FieldError(field, message)` y las excepciones de dominio: validación 400, no autenticado 401, prohibido 403, no encontrado 404, conflicto 409 y regla incumplida 422, con la conversión a `ProblemDetails` |
| `paging` | `PageRequest(page, size)` validado (`page` desde 0, `size` de 1 a 100, por defecto 20) y `Page<T>(items, page, size, total)` |
| `events` | `EventEnvelope<T>` con los campos del sobre y el puerto `EventPublisher` |

Se construye desde las imágenes que la usan con el contexto adicional `commons`.
