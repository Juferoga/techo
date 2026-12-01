# ADR 0007: SeaweedFS en lugar de MinIO

Estado: aceptada el 2026-12-01.

Verificación: probado solo en local: `smoke` de `techo-dev` comprueba credenciales y URL prefirmadas, internas y a través de Caddy. Sin probar: S3 de AWS y la subida desde un navegador real, con su política de CORS.

## Contexto

El sistema guarda fotos, documentos y recibos con la API de S3, incluidas las URL prefirmadas. El entorno local necesita un reemplazo de S3 que corra en un contenedor, con una imagen de versión exacta.

La opción habitual era MinIO. Su repositorio está archivado y avisa que ya no se mantiene. Además, el 2026-12-01 probamos los registros: la API pública de Docker Hub respondió 404 para `minio/minio` y quay.io rechazó listar sus etiquetas de forma anónima, mientras que con otras imágenes ambas consultas respondieron bien. Es una comprobación propia y hay que repetirla antes de citarla.

## Decisión

Usamos SeaweedFS, con la imagen fijada en `versiones.md`, como servicio `s3` en el puerto 9000. El bucket es `techo-files`, con los prefijos `units/` y `leases/`, de `contracts`; `maintenance/`, de `maintenance`; y `receipts/`, de la función `receipts`, que nombra cada objeto `receipts/{paymentId}.pdf`. El navegador usa URL prefirmadas contra `https://files.techo.localhost:8443`; entre contenedores se usa `http://s3:9000`. La firma se calcula con la dirección que vaya a usar quien consume la URL.

## Alternativas

| Alternativa | A favor | Por qué no |
| --- | --- | --- |
| Compilar MinIO desde el código | se conserva la herramienta conocida | habría que mantener la imagen de un proyecto que ya no se mantiene |
| Usar una copia de la imagen de un tercero | cambio mínimo | procedencia y actualizaciones sin garantía |
| Un emulador de varios servicios de AWS | cubriría más que archivos | más pesado y duplicaría las colas ya resueltas |
| Guardar en disco | muy simple | el código dejaría de usar S3 y no habría URL prefirmadas |
| S3 real | sin diferencias de comportamiento | no hay credenciales de AWS |

## Consecuencias

A favor:

- El entorno local se levanta con una imagen descargable y de versión fija.
- El código sigue usando la API de S3.

Costos:

- La compatibilidad con S3 no es total: políticas, permisos y casos límite pueden comportarse distinto. Que algo funcione en local no demuestra que funcione igual en S3, y el flujo prefirmado hay que probarlo en los dos.
- Una URL prefirmada sirve a quien la tenga y se puede usar varias veces hasta que vence; una carga sobre una llave existente reemplaza el objeto. En AWS, si se firma con credenciales temporales, vence cuando ellas vencen.
- La firma depende de la dirección que use quien consume la URL, así que hay una dirección pública y otra interna.
- Es una herramienta menos conocida y hay que aprender su configuración. El proyecto distingue además una edición Enterprise.

## Referencias

- [DP-S3-LOCAL](../referencias.md#25-decisiones-propias-del-proyecto). Decisión propia del proyecto: SeaweedFS como sustituto local de S3.
- [MINIO-REPO](https://github.com/minio/minio). El repositorio está archivado y ya no se mantiene. No dice nada sobre las imágenes publicadas; eso es la comprobación propia del contexto.
- [SEAWEED-REPO](https://github.com/seaweedfs/seaweedfs). API compatible con S3 y licencia Apache 2.0.
- [SEAWEED-S3](https://github.com/seaweedfs/seaweedfs/wiki/Amazon-S3-API). Operaciones soportadas, con URL prefirmadas. Matiz: hay diferencias con Amazon S3.
- [S3-PREFIRMADAS](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html). Alcance, reutilización, reemplazo de objetos y vencimiento de las URL.
