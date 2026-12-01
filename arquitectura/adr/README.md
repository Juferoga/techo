# Decisiones de arquitectura

Cada decisión grande tiene su ADR con contexto, decisión, alternativas, consecuencias con sus costos y referencias.

"Aceptada" quiere decir que la decisión está tomada, no que ya esté implementada. Debajo del estado, cada ADR tiene una línea de verificación que separa lo probado solo en local de lo que no se ha probado: AWS, GitHub y un navegador real no se han probado. Lo que dice "probado" se apoya en las pruebas de cada repo y en `smoke` de `techo-dev`; la raíz no las ejecuta.

Los consumidores idempotentes se registran en el 0003 y el outbox en el 0006.

Cada referencia usa un identificador de la [bibliografía verificada](../referencias.md). Si una fuente matiza o desaconseja lo que hacemos, el ADR lo dice. Donde no hay fuente, dice "Decisión propia del proyecto".

| ADR | Decisión |
| --- | --- |
| [0001](0001-microservicios.md) | microservicios |
| [0002](0002-authelia.md) | Authelia como proveedor de identidad |
| [0003](0003-sqs.md) | SQS para la mensajería |
| [0004](0004-esquema-por-servicio.md) | un esquema de Postgres por servicio en una instancia compartida |
| [0005](0005-forward-auth-local-alb-oidc-y-adaptador-de-identidad.md) | forward auth en local, `authenticate-oidc` en AWS y adaptador de identidad |
| [0006](0006-publicacion-sns-en-aws-y-rutas-en-local.md) | SNS con fan-out en AWS y outbox con rutas en local |
| [0007](0007-seaweedfs-en-lugar-de-minio.md) | SeaweedFS en lugar de MinIO |
| [0008](0008-computo-en-una-sola-maquina.md) | el código y Docker en una sola máquina |
| [0009](0009-flujo-trunk-y-promocion-de-la-misma-imagen.md) | flujo trunk y promoción de la misma imagen |
| [0010](0010-cabeceras-y-errores-http.md) | cabeceras y errores HTTP |
| [0011](0011-interes-de-mora-por-tramos.md) | interés de mora por tramos entre abonos |
| [0012](0012-confirmacion-de-adjuntos-ligada-a-solicitud-y-creador.md) | confirmación de adjuntos ligada a solicitud y creador |

## Cómo se cambia una decisión

Las fuentes sobre ADR ([ADR-NYGARD](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions), [ADR-FOWLER](https://martinfowler.com/bliki/ArchitectureDecisionRecord.html) y [ADR-AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html)) piden no reescribir una decisión aceptada: se reemplaza con otra y la anterior queda marcada.

El diseño cambió antes de la primera publicación y los ADR se corrigieron en su lugar. Eso se aparta de las tres fuentes y es decisión propia del proyecto. Desde la primera publicación, un cambio de decisión va en un ADR nuevo.
