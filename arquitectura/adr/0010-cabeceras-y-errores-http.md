# ADR 0010: cabeceras y errores HTTP

Estado: aceptada el 2026-12-01.

Verificación: probado solo en local, con las pruebas de cada repo y el recorrido de `smoke` de `techo-dev`, incluida la repetición de un pago. Sin probar: AWS y un navegador real.

## Contexto

Varios stacks deben correlacionar peticiones, reconocer quién llama y devolver errores con la misma forma.

## Decisión

Preferimos cabeceras estándar o de uso extendido. Las propias se escriben como `X-Palabras-Con-Guion`.

| Cabecera | Origen | Uso |
| --- | --- | --- |
| `traceparent` | W3C Trace Context | traza distribuida; si falta se genera y siempre se propaga |
| `tracestate` | W3C Trace Context | acompaña a `traceparent` |
| `X-Request-Id` | convención extendida | correlación; si falta se genera, se propaga y se devuelve en la respuesta |
| `X-Client` | propia | quién llama: `web`, `admin`, `bot` o `job` |
| `Remote-User`, `Remote-Email`, `Remote-Name`, `Remote-Groups` | Authelia | identidad entre la entrada y los servicios |
| `X-Api-Key` | convención extendida | llamadas del bot a `portal-api` |
| `Idempotency-Key` | borrador de la IETF | obligatoria al registrar pagos; se acepta con o sin comillas |

Con `Idempotency-Key`, la misma llave con el mismo cuerpo devuelve la respuesta original; con otro cuerpo, 422. La llave se conserva con el pago.

Los errores van en `application/problem+json`, según RFC 9457: `{type, title, status, detail, instance, code, requestId, errors[]}`. `title` y `detail` van en español. `code`, `requestId` y `errors` son extensiones del proyecto.

## Alternativas

| Alternativa | A favor | Por qué no |
| --- | --- | --- |
| Nombrar lo propio sin `X-`, como `Techo-Client` | es lo que sugieren las RFC para campos de uso limitado | preferimos un mismo aspecto para las tres cabeceras `X-` |
| Usar solo `traceparent` | un estándar y una cabecera menos | queremos un identificador simple para buscar en logs y devolverlo al cliente |
| Formato de error propio | libertad total | ya existe un formato estándar y extensible |

## Consecuencias

A favor:

- Un error y su petición se buscan con el mismo `requestId` en todos los servicios que lo registren.
- Los clientes leen un solo formato de error.

Costos y desviaciones:

- RFC 6648 dice que quien crea parámetros no debería prefijarlos con `X-`, y RFC 9110 que los nombres de campo nuevos no deberían llevarlo. Aun así usamos `X-Request-Id`, `X-Api-Key` y `X-Client`. En las dos primeras seguimos una costumbre. `X-Client` es nuestra y no tiene esa excusa: es consistencia, y RFC 9110 sugeriría un prefijo con el nombre de la aplicación. RFC 6648 no se pronuncia sobre conservar los `X-` que ya existen ni prohíbe los parámetros privados.
- `X-Request-Id` no es un estándar. Heroku y Envoy lo usan y tratan distinto el valor que llega de fuera. Nosotros conservamos el entrante; conviene limitar largo y caracteres antes de escribirlo en un log. No encontramos una fuente verificada para el nombre `X-Api-Key`.
- `traceparent` y `tracestate` no deben llevar datos personales. Un identificador en los logs no es trazado distribuido: los contratos no definen dónde registrar operaciones y tiempos.
- El valor de `X-Client` lo declara quien llama y el contrato no pide que la entrada lo borre. Sirve para registro y nunca para autorizar.
- `Idempotency-Key` es un borrador de Internet y puede cambiar. El borrador exige una cadena entre comillas; aceptarla sin comillas es una desviación. El 422 al reusarla con otro cuerpo coincide con el borrador, y exige guardar lo necesario para comparar cuerpos y repetir la respuesta. Como la llave se conserva con el pago, no caduca por separado y su almacenamiento crece con los pagos. El borrador además recomienda un UUID. Como él, respondemos 400 si falta una llave obligatoria y 409 si la original sigue en curso; `payments` lo hace así.
- Con RFC 9457 el cliente identifica el problema por `type`, no por `code`, y debe ignorar las extensiones que no conozca. `title` no debería cambiar entre casos del mismo problema y el cliente no debería interpretar `detail`.
- La convención de la API usa `PUT` para reemplazar o actualizar. RFC 9110 define `PUT` como crear o reemplazar el estado completo: usarlo como cambio parcial no es compatible y habría que usar otro recurso o `PATCH`.

## Referencias

- Decisión propia del proyecto: el uso de `X-`, `X-Client`, `X-Api-Key`, las extensiones del error y aceptar la llave sin comillas.
- [DP-REQUEST-ID](../referencias.md#25-decisiones-propias-del-proyecto). Decisión propia del proyecto: nombre, generación y confianza de `X-Request-Id`.
- [IETF-RFC6648](https://www.rfc-editor.org/rfc/rfc6648.html). Desaconseja el prefijo `X-` en parámetros nuevos.
- [HTTP-NOMBRES](https://www.rfc-editor.org/rfc/rfc9110.html#section-16.3.2.1). Desaconseja `X-` en campos nuevos y sugiere prefijar con el nombre del uso.
- [IANA-CAMPOS](https://www.iana.org/assignments/http-fields/http-fields.xhtml). `traceparent` y `tracestate` figuran como permanentes; en la búsqueda no aparecieron `X-Request-ID` ni `Idempotency-Key`.
- [W3C-TRACE](https://www.w3.org/TR/trace-context/). Formato de `traceparent`. Matiz: sin datos personales o sensibles.
- [REQID-HEROKU](https://devcenter.heroku.com/articles/http-request-id) y [REQID-ENVOY](https://www.envoyproxy.io/docs/envoy/latest/configuration/http/http_conn_man/headers). Uso de `X-Request-ID` en dos productos. Matiz: son convenciones de proveedor.
- [MS-TRAZADO](https://microservices.io/patterns/observability/distributed-tracing.html). El trazado distribuido también registra operaciones y tiempos en un servicio central.
- [IETF-IDEMPOTENCIA](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/). Sintaxis y respuestas de la llave. Matiz: es trabajo en curso.
- [IETF-RFC9457](https://www.rfc-editor.org/rfc/rfc9457.html). Formato de error y reglas de sus miembros; reemplaza a RFC 7807.
- [IETF-RFC9110](https://www.rfc-editor.org/rfc/rfc9110.html). Semántica de los métodos. Matiz: `PUT` reemplaza.
