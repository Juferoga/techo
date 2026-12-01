# ADR 0006: SNS con fan-out en AWS y outbox con rutas en local

Estado: aceptada el 2026-12-01.

Verificación: `sqs-routes` se probó solo en local; `smoke` de `techo-dev` comprueba que llega el correo de los eventos que tienen productor. Los publicadores de `sns` solo se probaron con dobles. El tema, los filtros, los permisos y las DLQ de las suscripciones están escritos en Terraform en `techo-infra`, que solo se valida y no se ha aplicado. Sin probar: AWS.

## Contexto

Un evento puede tener que llegar a una o varias colas. En AWS eso lo resuelve SNS. En local usamos ElasticMQ, que ofrece colas con la API de SQS, pero no usamos temas de SNS. Además, guardar un cambio y publicar su evento no puede quedar a medias.

## Decisión

Los productores con base de datos guardan el evento en su `outbox_events` en la misma transacción que el cambio, y un relevo lo publica. La variable `EVENT_PUBLISHER` elige el último paso. El sobre es `{eventId, eventType, version, occurredAt, requestId, traceparent, source, data}` y el mensaje lleva además el atributo `eventType`.

| Aspecto | Local: `sqs-routes` | AWS: `sns` |
| --- | --- | --- |
| Qué hace el relevo | envía a cada cola de destino | publica una vez en el tema `techo-domain-events` |
| Dónde está el enrutamiento | en `eventos/rutas.json`, que lee el productor | en la política de filtro por `eventType` de cada suscripción |
| Quién reparte | el relevo | SNS |
| Agregar un destino | cambiar la tabla de rutas que va en las imágenes | cambiar la infraestructura, sin tocar productores |
| Falla parcial | puede quedar en unas colas y en otras no | SNS reintenta la entrega por suscripción |

En AWS cada suscripción de cola usa entrega de mensaje crudo (raw message delivery) para conservar el sobre, con un máximo de 10 atributos por mensaje. Cada suscripción tiene además su propia DLQ.

Hoy tienen outbox `contracts`, `payments` y `maintenance`. Sus relevos no son iguales: `contracts` publica cada 2 s en lotes de 20; `payments` toma lotes de 10 con `FOR UPDATE SKIP LOCKED`; `maintenance` publica de a un evento por transacción, también con `SKIP LOCKED`, y se detiene en el primer fallo. Los tres reintentan sin límite. Cada uno expone los contadores `outbox_published_total` y `outbox_failed_total`, como pide [api.md](../../contratos/api.md).

`reminders` y `receipts`, construidas y probadas en local, no tienen base ni outbox: publican directo con el mismo sobre, a la cola con `sqs-routes` y al tema con `sns`.

## Alternativas

| Alternativa | A favor | Por qué no |
| --- | --- | --- |
| Rutas desde el productor en todos los ambientes | un solo comportamiento | cada productor tendría que conocer a sus consumidores en la nube |
| Un emulador de SNS en local | camino más parecido a AWS | agrega una dependencia fuera de las imágenes acordadas |
| Publicar sin outbox | menos código | un fallo entre guardar y publicar perdería el evento |
| Capturar cambios de la base | sin relevo propio | requiere más infraestructura |

## Consecuencias

A favor:

- El dominio y el outbox son iguales en ambos ambientes: cambia el adaptador de publicación.
- En AWS un consumidor nuevo se suscribe sin cambiar productores.

Costos y riesgos:

- La tabla de rutas y las políticas de filtro son dos fuentes que se pueden desalinear. Conviene una validación que las compare.
- En local el productor sí conoce los destinos, así que ahí no hay un publicador desacoplado de sus suscriptores.
- Las pruebas locales no ejercitan los filtros, los permisos ni los reintentos de SNS.
- El filtro actúa sobre atributos salvo que se cambie su alcance, así que el relevo debe publicar siempre `eventType`. Un cambio de política puede tardar hasta 15 minutos en aplicarse por completo.
- Con entrega cruda hacia SQS, SNS descarta los mensajes con más de 10 atributos. El contexto de traza va dentro del sobre.
- El relevo puede publicar un mensaje más de una vez, y publicar en orden consultando la tabla es complicado. Aunque publique en orden, una cola estándar puede desordenar y duplicar. Por eso ningún consumidor depende del orden.
- La DLQ de una cola cubre fallos de consumo, no de entrega desde SNS. Sin DLQ en la suscripción, SNS descartaría el mensaje ante un error de cliente o al agotar reintentos; por eso hay una por suscripción, que son más recursos que crear y vigilar.
- Las funciones no tendrán de dónde reintentar si la publicación falla: `receipts` depende de que la solicitud vuelva de su cola: si publicar falla, informa el mensaje como fallido y no lo borra. `reminders` depende de una nueva ejecución para la misma fecha, que repite el mismo `eventId`. Ambos caminos solo se probaron con dobles.
- El outbox agrega retraso, una tabla que limpiar y un proceso que vigilar.
- La saga del pago se coordina por coreografía. Si falla el recibo no se compensa nada: el pago sigue válido, el recibo queda fallido y se reintenta. Es recuperación hacia adelante, distinta del ejemplo de las fuentes, que deshace pasos cuando se viola una regla de negocio. En local la saga termina: con `receipts` levantada el recibo pasa de `REQUESTED` a `READY` y `smoke` lo comprueba; sin la función se queda en `REQUESTED`. El reintento tras `receipt.failed` solo se probó con dobles.

## Referencias

- Decisión propia del proyecto: la tabla de rutas en local, la publicación directa desde las funciones y el reintento del recibo sin compensación.
- [MS-OUTBOX](https://microservices.io/patterns/data/transactional-outbox.html) y [AWS-OUTBOX](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html). El outbox resuelve la doble escritura sin 2PC. Matices: puede haber duplicados y hay que atender el orden.
- [MS-POLLING](https://microservices.io/patterns/data/polling-publisher.html). Publicar consultando la tabla. Matiz: conservar el orden es complicado. El contrato no fija cómo funciona el relevo.
- [MS-CONSUMIDOR-IDEMPOTENTE](https://microservices.io/patterns/communication-style/idempotent-consumer.html). Registrar en la base los identificadores procesados.
- [SNS-FANOUT](https://docs.aws.amazon.com/sns/latest/dg/sns-sqs-as-subscriber.html). Colas suscritas a un tema.
- [SNS-ALCANCE](https://docs.aws.amazon.com/sns/latest/dg/sns-message-filtering-scope.html) y [SNS-POLITICAS](https://docs.aws.amazon.com/sns/latest/dg/sns-subscription-filter-policies.html). El filtro mira atributos por defecto. Matiz: un cambio tarda hasta 15 minutos.
- [SNS-RAW](https://docs.aws.amazon.com/sns/latest/dg/sns-large-payload-raw-message-delivery.html). La entrega cruda quita la envoltura de SNS. Matiz: admite 10 atributos como máximo hacia SQS.
- [SNS-DLQ](https://docs.aws.amazon.com/sns/latest/dg/sns-dead-letter-queues.html). Qué pasa con lo que SNS no logra entregar.
- [SQS-ESTANDAR](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues.html). Las colas estándar pueden duplicar y desordenar.
- [AWS-PUBSUB](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/publish-subscribe.html). Desacople por un intermediario. Matiz: en general no garantiza la entrega a todo suscriptor ni el orden.
- [MS-SAGA](https://microservices.io/patterns/data/saga.html) y [AWS-SAGA-COREOGRAFIA](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga-choreography.html). Saga coordinada por eventos. Matices: no hay reversión automática ni aislamiento, y AWS la ve adecuada con pocos participantes.
