# Convenciones HTTP

Los OpenAPI de cada API y servicio se agregan en `openapi/` antes de la fase en que se construyen.

- API REST (RFC 9110). `GET` para leer, con los ids en la ruta. `POST` para crear y para acciones, `PUT` para reemplazar o actualizar y `DELETE` para borrar o anular.
- Recursos en inglés, en plural y en kebab-case. Sin prefijo de versión.
- Todo servicio expone `GET /health` (200 con `{"status":"UP"}`) y `GET /metrics` en formato Prometheus.
- Cuerpos JSON en camelCase.
- Páginas: entran `page` y `size` en la query; sale `{items, page, size, total}`.
- Errores en `application/problem+json` (RFC 9457): `{type, title, status, detail, instance, code, requestId, errors[]}`. `title` y `detail` en español; `code`, `requestId` y `errors` son extensiones del proyecto.
- Dinero en pesos enteros. Fechas ISO 8601. Zona `America/Bogota`.

## Observabilidad común

- Cada servicio HTTP escribe una línea de registro por petición, en JSON, con `requestId`, `method`, `route` (la plantilla, no los ids), `status` y `durationMs`. Sin datos personales, cuerpos ni cabeceras. `/health` y `/metrics` no se registran.
- Todo servicio con outbox expone los contadores `outbox_published_total` y `outbox_failed_total`.
- Una ruta desconocida, incluida `/error`, responde 404 en `application/problem+json`.

## Reglas comunes a todos los lenguajes

- `X-Request-Id` válido: `[A-Za-z0-9._-]{1,128}`. Si falta o no cumple, se reemplaza por un UUID.
- `tracestate` inválido o de más de 512 caracteres se descarta entero (el límite es decisión propia).
- `X-Client` dice quién originó la petición: se propaga sin cambios en las llamadas internas. Las tareas sin origen externo usan `job`.
- `Remote-Name` puede traer caracteres no ASCII y no se rechaza por eso. `Remote-Groups` separa los grupos con coma.
- En los errores, `type` es `about:blank` y `title` la frase HTTP en español. Distinguir casos por `code` es una convención propia.
- `code` genéricos: `VALIDATION_ERROR` (400), `UNAUTHENTICATED` (401), `FORBIDDEN` (403), `NOT_FOUND` (404), `CONFLICT` (409) y `RULE_VIOLATION` (422). Un servicio puede usar uno más específico en mayúsculas con guion bajo. Un fallo inesperado es `INTERNAL_ERROR` (500) sin detalles internos, y uno de una dependencia, `UPSTREAM_ERROR` (502 o 503).
- `errors` es una lista de `{field, message}`; va vacía cuando no aplica.
- `Idempotency-Key`: si falta, 400; si la petición original sigue en curso, 409.
- Sin sesión, `/api/*` responde 401 y las páginas redirigen al login. En AWS son dos reglas del ALB, con `deny` y `authenticate`.

## Cabeceras

Se prefieren las estándar o de uso extendido. Las propias son `X-Palabras-Con-Guion`. RFC 6648 desaconseja el prefijo `X-` en nombres nuevos: usarlo en `X-Request-Id` (convención extendida), `X-Api-Key` (convención extendida) y `X-Client` (propia) es una decisión consciente que explica un ADR.

| Cabecera | Origen | Uso |
| --- | --- | --- |
| `traceparent`, `tracestate` | W3C Trace Context | traza distribuida; si falta se genera y siempre se propaga |
| `X-Request-Id` | convención extendida | correlación de la petición; si falta se genera, se propaga y se devuelve en la respuesta |
| `X-Client` | propia | quién llama: `web`, `admin`, `bot` o `job` |
| `Remote-User`, `Remote-Email`, `Remote-Name`, `Remote-Groups` | Authelia | identidad entre el gateway y los servicios; ver `identidad.md` |
| `X-Api-Key` | convención extendida | llamadas del bot a `portal-api` |
| `Idempotency-Key` | borrador de la IETF | obligatoria al registrar pagos; se acepta con o sin comillas. La misma llave con el mismo cuerpo devuelve la respuesta original; con otro cuerpo, 422. Se conserva con el pago |

## Recursos por servicio

| Servicio | Recursos |
| --- | --- |
| contracts | `/buildings`, `/units`, `/leases`, `/ipc-rates` |
| payments | `/invoices`, `/payments`, `/balances`, `/receipts` |
| maintenance | `/requests`, `/attachments` |
| portal-api | `/session`, `/home`, `/leases`, `/invoices`, `/payments`, `/maintenance-requests`, `/uploads`, `/telegram-links`, `/bot/*` |
| admin-api | `/session`, `/dashboard`, `/users`, `/buildings`, `/units`, `/leases`, `/invoices`, `/maintenance-requests` |
| bot | `/messages`, `/link-codes`; en modo falso `/fake/updates` y `/fake/outbox` |
| notifications | solo salud y métricas |

`portal-api` llama a `POST /link-codes` del bot; `notifications` llama a `POST /messages`. `reminders` lee de payments las cuentas por vencer.
