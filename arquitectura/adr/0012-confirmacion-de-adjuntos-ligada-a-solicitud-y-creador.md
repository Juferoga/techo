# ADR 0012: confirmación de adjuntos ligada a solicitud y creador

Estado: aceptada el 2026-12-01.

Verificación: probado solo en local. `maintenance` lo prueba con H2 y un doble de S3, y `portal-api` con dobles de los servicios. `smoke` de `techo-dev` comprueba que un inquilino ajeno recibe 404 al confirmar. Sin probar: S3 de AWS y un navegador real.

## Contexto

Las fotos se suben en tres pasos: se pide una URL prefirmada, se carga el archivo y se confirma. La confirmación nombra el adjunto por su identificador. `portal-api` autoriza por el dueño de la solicitud, pero por sí sola no sabe si un adjunto pertenece a esa solicitud ni quién lo creó. `maintenance` sí lo sabe, pero no decide por rol. Sin ligar los tres datos, alguien podría presentar una solicitud propia junto al adjunto de otra.

## Decisión

`POST /attachments/{id}/confirmation` exige `{requestId}` en el cuerpo y `Remote-User`. `maintenance` solo encuentra el adjunto si es de esa solicitud y lo creó ese usuario (`uploaded_by`). Si no, responde 404 sin cambiar nada, igual que si no existiera y aunque ya esté confirmado. Después comprueba que el objeto exista en el almacenamiento y repite la comprobación dentro de la transacción que confirma.

Antes de reenviar, `portal-api` comprueba que la solicitud sea de quien llama como inquilino o esté asignada a quien llama como técnico. También envía `Remote-User` al pedir la carga, en las rutas del portal y en las del bot.

La regla está en [http.md](../../contratos/http.md). El código está en `services/techo-maintenance/src/main/java/co/techo/maintenance/attachment/AttachmentService.java` y en `services/techo-portal-api/src/main/java/co/techo/portal/uploads/UploadService.java`.

## Alternativas

| Alternativa | A favor | Por qué no |
| --- | --- | --- |
| Confirmar solo con el identificador del adjunto | una entrada más corta | quien conozca el identificador podría confirmar lo ajeno |
| Comprobar todo en `portal-api` | un solo lugar de autorización | necesitaría leer de `maintenance` a quién pertenece cada adjunto, incluso los pendientes, que el detalle no muestra |
| Responder 403 ante un adjunto ajeno | el error sería más explícito | revelaría que el adjunto existe |
| Un token firmado por cada carga | no dependería de la identidad propagada | agrega llaves que guardar y rotar |

La comparación es una valoración del proyecto.

## Consecuencias

A favor:

- Cada capa comprueba lo que conoce: la API, el dueño de la solicitud; el servicio, el vínculo del adjunto.
- Un identificador ajeno no se distingue de uno inexistente.

Costos y límites:

- `maintenance` confía en el `Remote-User` que llega por la red interna: quien alcance su puerto puede declararlo.
- Solo quien pidió la carga puede confirmarla; no la puede terminar otra persona con acceso a la solicitud.
- La URL prefirmada sigue sirviendo a quien la tenga hasta que vence, a los 15 minutos, y una segunda carga reemplaza el objeto aunque ya esté confirmado.
- No se revisa el contenido ni el tamaño del archivo: la firma fija la llave y el `Content-Type`.
- La regla es de las fotos de mantenimiento. En `contracts`, registrar una foto de unidad o un documento comprueba la llave entregada, no quién la pidió ni si el archivo se cargó.

## Referencias

- Decisión propia del proyecto: ligar la confirmación a la solicitud y al creador, responder 404 y repartir las comprobaciones entre la API y el servicio.
- [S3-PREFIRMADAS](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html). Quien tenga la URL puede usarla, varias veces, hasta que venza, y una carga sobre una llave existente reemplaza el objeto.
