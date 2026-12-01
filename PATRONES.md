# Patrones

## Implementados en este repo

Ninguno. El repo raíz reúne la documentación, los contratos y sus validaciones. El módulo `tests/repository.py` solo lee archivos del repo y no es el patrón Repository.

Las tablas de abajo describen el código de los demás repos. El detalle y los matices completos están en el `PATRONES.md` de cada uno. Las referencias usan la [bibliografía verificada](arquitectura/referencias.md).

## Cómo leer el estado

| Estado | Qué quiere decir |
| --- | --- |
| Implementado | hay código propio o configuración que lo aplica, y está en la tabla de ubicaciones |
| Implementado en parte | existe una parte; la columna de matices dice cuál falta |
| No implementado | no hay código, aunque el diseño lo mencione |

Ningún estado dice que algo se haya probado en AWS, en GitHub o en un navegador real: eso no se ha probado.

## Patrones de la materia

| Patrón | Estado | Por qué y qué falta | Referencias y matices |
| --- | --- | --- | --- |
| Backend for Frontend | Implementado | `portal-api` sirve al portal y al bot; `admin-api`, a la consola | [BFF-NEWMAN](https://samnewman.io/patterns/architectural/bff/). Matices: el autor prefiere un backend por experiencia y `portal-api` atiende dos; para una sola interfaz web lo justifica sobre todo si hay bastante agregación, y `admin-api` casi solo reenvía |
| API Gateway | Implementado en parte | en local Caddy es la entrada única y enruta a cada API, sin componer respuestas. El ALB de AWS solo está escrito en Terraform, sin aplicar | [MS-GATEWAY](https://microservices.io/patterns/apigateway.html). Matiz: es otra pieza que operar y un salto de red; en AWS no se prevé crear un API Gateway |
| Facade | Implementado | `HomeService` da una operación sobre varios servicios; los fronts y `techo-stack` esconden varios pasos detrás de una sola interfaz | [GOF-FACADE](https://refactoring.guru/design-patterns/facade). Matiz: la fuente lo define sobre clases; llamar fachada a un servicio completo es Decisión propia del proyecto |
| Repository | Implementado | los casos de uso piden y guardan objetos por interfaces, con otra implementación en las pruebas | [POEAA-REPOSITORY](https://martinfowler.com/eaaCatalog/repository.html). Matices: no es un patrón GoF; la fuente lo ve útil sobre todo con dominios complejos y estos son pequeños |
| Unit of Work | Implementado | el cambio y sus eventos se confirman juntos | [POEAA-UOW](https://martinfowler.com/eaaCatalog/unitOfWork.html). Matices: no es un patrón GoF; en los servicios Java el seguimiento de cambios es de Hibernate y lo propio es el puerto que marca la transacción; en `payments` el registro de cambios es propio |
| Strategy | Implementado | interés de mora en `payments`, con dos estrategias; incremento por IPC en `contracts` | [GOF-STRATEGY](https://refactoring.guru/design-patterns/strategy). Matiz: el incremento tiene una sola estrategia en producción y la fuente dice que con pocos algoritmos el patrón puede sobrar |
| State | Implementado | ciclo del contrato, estado de la unidad y ciclo de la solicitud de mantenimiento | [GOF-STATE](https://refactoring.guru/design-patterns/state). Matiz: la fuente advierte que puede sobrar con pocos estados |
| Observer | Implementado en parte | solo el mecanismo de suscripción de RxJS y de las señales de Angular en la consola; no hay un Observer propio en el dominio | [GOF-OBSERVER](https://refactoring.guru/design-patterns/observer). Matiz: el relevo del outbox consulta una tabla y no es un Observer |
| Publish-Subscribe | Implementado en parte | en local el productor envía a cada cola según una tabla de rutas. El tema de SNS y sus suscripciones solo están escritos en Terraform, sin aplicar, así que no hay un intermediario que reparta | [AWS-PUBSUB](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/publish-subscribe.html) y [SNS-FANOUT](https://docs.aws.amazon.com/sns/latest/dg/sns-sqs-as-subscriber.html). Matiz: no garantiza orden ni entrega única; el publicador de SNS solo se probó con dobles |
| Adapter | Implementado | el bot habla con Telegram o con el modo falso por una interfaz; `notifications` pone el correo y el bot bajo una misma forma | [GOF-ADAPTER](https://refactoring.guru/design-patterns/adapter). Matiz: en `notifications` son funciones que devuelven objetos y la fuente lo describe con clases |
| Template Method | Implementado | `techo-receipts` fija el esqueleto de armado y serialización del recibo PDF en `ReceiptDocumentTemplate` y delega las secciones en `PaymentReceiptTemplate` | [GOF-TEMPLATE](https://refactoring.guru/design-patterns/template-method) |
| Builder | Implementado | cuentas de cobro en `payments` y mensajes en `notifications` | [GOF-BUILDER](https://refactoring.guru/design-patterns/builder). Matiz: la fuente lo reserva para objetos complejos y dice que el director es opcional |
| Factory | Implementado en parte | solo fábricas simples; no hay Factory Method ni Abstract Factory | [GOF-FACTORIES](https://refactoring.guru/design-patterns/factory-comparison) y [DP-FACTORY](arquitectura/referencias.md#25-decisiones-propias-del-proyecto). Matiz: una fábrica simple no es un patrón GoF |
| Saga por coreografía | Implementado | `payments` solicita el recibo y procesa el resultado; `techo-receipts` genera el PDF y responde `receipt.generated` o `receipt.failed` | [MS-SAGA](https://microservices.io/patterns/data/saga.html) y [AWS-SAGA-COREOGRAFIA](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga-choreography.html). Matiz: no compensa, reintenta el recibo; cada lado está probado con dobles y falta integrarlo en Compose |
| Circuit Breaker | Implementado | llamadas entre APIs y servicios, publicación de `contracts` y dependencias de `notifications` | [MS-CIRCUIT-BREAKER](https://microservices.io/patterns/reliability/circuit-breaker.html). Matiz: la fuente cuenta fallos consecutivos y varios repos usan la proporción de fallos de una ventana |
| Retry | Implementado | solo en operaciones que se pueden repetir, con espera creciente | [AWS-RETRY](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/retry-backoff.html) y [AWS-WA-REINTENTOS](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel05-bp03.html). Matiz: reintentar en varias capas multiplica la carga; `notifications` combina su reintento con la reentrega de la cola |
| Transactional Outbox | Implementado | `contracts`, `payments` y `maintenance` guardan el evento con el cambio y un relevo lo publica ([ADR 0006](arquitectura/adr/0006-publicacion-sns-en-aws-y-rutas-en-local.md)) | [MS-OUTBOX](https://microservices.io/patterns/data/transactional-outbox.html), [MS-POLLING](https://microservices.io/patterns/data/polling-publisher.html) y [AWS-OUTBOX](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html). Matiz: puede publicar duplicados y no se promete orden |
| Database per Service | Implementado | variante de un esquema y un usuario por servicio en una instancia compartida ([ADR 0004](arquitectura/adr/0004-esquema-por-servicio.md)) | [MS-DBPS](https://microservices.io/patterns/data/database-per-service.html) y [DP-ESQUEMA](arquitectura/referencias.md#25-decisiones-propias-del-proyecto). Matiz: [AWS-WA-ACOPLAMIENTO](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp02.html) cuenta como antipatrón compartir base de datos |
| Strangler Fig | No implementado | no está implementado ni planeado; ver más abajo | [FOWLER-STRANGLER](https://martinfowler.com/bliki/StranglerFigApplication.html) |
| Sidecar | No implementado | no está implementado ni planeado; ver más abajo | [AZURE-SIDECAR](https://learn.microsoft.com/en-us/azure/architecture/patterns/sidecar) |

## Otros patrones que sostienen el diseño

| Patrón | Estado | Por qué y qué falta | Referencias y matices |
| --- | --- | --- | --- |
| Puertos y adaptadores, incluida la identidad | Implementado | cada API cambia la fuente de identidad según `IDENTITY_PROVIDER`; la publicación, el almacenamiento y los servicios externos se reemplazan en las pruebas. `alb-oidc` solo se probó con llaves propias | [AWS-HEXAGONAL](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/hexagonal-architecture.html) y [DP-IDENTIDAD](arquitectura/referencias.md#25-decisiones-propias-del-proyecto). Matiz: puertos y adaptadores es un patrón de arquitectura y no equivale al Adapter de GoF |
| Autenticación en la entrada | Implementado en parte | Caddy hace forward auth contra Authelia; `authenticate-oidc` en el ALB solo está escrito en Terraform, sin aplicar ([ADR 0005](arquitectura/adr/0005-forward-auth-local-alb-oidc-y-adaptador-de-identidad.md)) | [CADDY-FORWARD-AUTH](https://caddyserver.com/docs/caddyfile/directives/forward_auth) y [AWS-ALB-AUTH](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-authenticate-users.html) |
| Idempotent Consumer | Implementado | `payments` registra el evento en la transacción del efecto; `notifications` lo registra después de enviar y marca cada entrega | [MS-CONSUMIDOR-IDEMPOTENTE](https://microservices.io/patterns/communication-style/idempotent-consumer.html) y [SQS-AL-MENOS-UNA](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html). Matiz: un correo no cabe en una transacción, así que `notifications` puede repetir un aviso |
| Receptor idempotente por HTTP | Implementado | `POST /payments` guarda la llave, la huella de la petición y la respuesta | [FOWLER-RECEPTOR-IDEMPOTENTE](https://martinfowler.com/articles/patterns-of-distributed-systems/idempotent-receiver.html) y [IETF-IDEMPOTENCIA](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/). Matiz: lo segundo es un borrador |
| Dead Letter Queue | Implementado en parte | en local ElasticMQ aparta los mensajes tras 5 recepciones, sin aplicar la retención. Las colas de AWS solo están escritas en Terraform, sin aplicar ([ADR 0003](arquitectura/adr/0003-sqs.md)) | [SQS-DLQ](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html) |
| Log Aggregation | Implementado | en local, los registros de los contenedores llegan a Loki por Alloy | [MS-LOGS](https://microservices.io/patterns/observability/application-logging.html) |

## Dónde está cada uno

La ruta del archivo es relativa a la carpeta del repo, que está en [repos.md](contratos/repos.md). Una prueba de la raíz comprueba que cada archivo existe y contiene los símbolos cuando esa carpeta está presente.

| Patrón | Repo | Archivo | Símbolos |
| --- | --- | --- | --- |
| Backend for Frontend | techo-portal-api | `src/main/java/co/techo/portal/home/HomeService.java` | `HomeService` |
| Backend for Frontend | techo-portal-api | `src/main/java/co/techo/portal/access/AccessInterceptor.java` | `AccessInterceptor` |
| Backend for Frontend | techo-admin-api | `src/main/java/co/techo/adminapi/dashboard/DashboardService.java` | `DashboardService` |
| Backend for Frontend | techo-admin-api | `src/main/java/co/techo/adminapi/web/AdminAuthorizationFilter.java` | `AdminAuthorizationFilter` |
| API Gateway | techo-dev | `images/caddy/Caddyfile` | `application`, `forward_identity` |
| Facade | techo-portal-api | `src/main/java/co/techo/portal/home/HomeService.java` | `HomeService` |
| Facade | techo-admin | `src/app/core/files/presigned-upload.ts` | `PresignedUpload` |
| Facade | techo-web | `src/api/portalApi.ts` | `portalApi` |
| Facade | techo-dev | `src/techo_stack/cli.py` | `Application` |
| Repository | techo-contracts | `src/main/java/co/techo/contracts/lease/LeaseRepository.java` | `LeaseRepository` |
| Repository | techo-contracts | `src/main/java/co/techo/contracts/lease/JpaLeaseRepository.java` | `JpaLeaseRepository` |
| Repository | techo-payments | `src/invoices/invoice-repository.ts` | `InvoiceRepository` |
| Repository | techo-payments | `src/invoices/postgres-invoice-repository.ts` | `PostgresInvoiceRepository` |
| Repository | techo-maintenance | `src/main/java/co/techo/maintenance/request/RequestRepository.java` | `RequestRepository` |
| Repository | techo-maintenance | `src/main/java/co/techo/maintenance/request/JpaRequestRepository.java` | `JpaRequestRepository` |
| Repository | techo-bot | `src/techo_bot/linking/postgres.py` | `PostgresLinkRepository` |
| Unit of Work | techo-contracts | `src/main/java/co/techo/contracts/platform/JtaUnitOfWork.java` | `JtaUnitOfWork` |
| Unit of Work | techo-payments | `src/persistence/postgres-transaction-runner.ts` | `PostgresTransactionRunner` |
| Unit of Work | techo-payments | `src/persistence/change-tracker.ts` | `ChangeTracker` |
| Unit of Work | techo-maintenance | `src/main/java/co/techo/maintenance/shared/TransactionalUnitOfWork.java` | `TransactionalUnitOfWork` |
| Strategy | techo-payments | `src/late-fees/late-fee-strategy.ts` | `LateFeeStrategy`, `ProratedMonthlyRateStrategy`, `NoLateFeeStrategy` |
| Strategy | techo-contracts | `src/main/java/co/techo/contracts/lease/increase/RentIncreaseStrategy.java` | `RentIncreaseStrategy` |
| Strategy | techo-contracts | `src/main/java/co/techo/contracts/lease/increase/IpcRentIncreaseStrategy.java` | `IpcRentIncreaseStrategy` |
| State | techo-contracts | `src/main/java/co/techo/contracts/lease/state/LeaseState.java` | `LeaseState` |
| State | techo-contracts | `src/main/java/co/techo/contracts/lease/state/ActiveLease.java` | `ActiveLease` |
| State | techo-contracts | `src/main/java/co/techo/contracts/unit/state/UnitState.java` | `UnitState` |
| State | techo-maintenance | `src/main/java/co/techo/maintenance/request/RequestState.java` | `RequestState` |
| State | techo-maintenance | `src/main/java/co/techo/maintenance/request/MaintenanceRequest.java` | `MaintenanceRequest` |
| Observer | techo-admin | `src/app/core/state/loadable.ts` | `Loadable` |
| Observer | techo-admin | `src/app/core/state/submission.ts` | `Submission` |
| Publish-Subscribe | techo-contracts | `src/main/java/co/techo/contracts/outbox/publisher/SqsRoutesPublisher.java` | `SqsRoutesPublisher` |
| Publish-Subscribe | techo-contracts | `src/main/java/co/techo/contracts/outbox/publisher/SnsPublisher.java` | `SnsPublisher` |
| Publish-Subscribe | techo-payments | `src/messaging/event-publisher.ts` | `SqsRoutesEventPublisher`, `SnsEventPublisher` |
| Publish-Subscribe | techo-maintenance | `src/main/java/co/techo/maintenance/outbox/SqsRoutesEventPublisher.java` | `SqsRoutesEventPublisher` |
| Publish-Subscribe | techo-maintenance | `src/main/java/co/techo/maintenance/outbox/SnsEventPublisher.java` | `SnsEventPublisher` |
| Publish-Subscribe | techo-notifications | `src/events/consumer.js` | `createConsumer` |
| Adapter | techo-bot | `src/techo_bot/transports/telegram.py` | `TelegramTransport` |
| Adapter | techo-bot | `src/techo_bot/conversation/messages.py` | `ChatTransport` |
| Adapter | techo-notifications | `src/channels/emailChannel.js` | `createEmailChannel` |
| Adapter | techo-notifications | `src/channels/telegramChannel.js` | `createTelegramChannel` |
| Builder | techo-payments | `src/invoices/invoice-builder.ts` | `InvoiceBuilder` |
| Builder | techo-notifications | `src/templates/messageBuilders.js` | `PlainTextMessageBuilder`, `HtmlMessageBuilder` |
| Factory | techo-contracts | `src/main/java/co/techo/contracts/outbox/publisher/TransportFactory.java` | `TransportFactory` |
| Factory | techo-admin-api | `src/main/java/co/techo/adminapi/identity/IdentityProviderFactory.java` | `IdentityProviderFactory` |
| Factory | techo-notifications | `src/templates/notificationContents.js` | `contentFor` |
| Saga por coreografía | techo-payments | `src/payments/register-payment.service.ts` | `RegisterPaymentService` |
| Saga por coreografía | techo-payments | `src/receipts/receipt-results.handler.ts` | `ReceiptResultsHandler` |
| Saga por coreografía | techo-receipts | `src/handler.js` | `createHandler` |
| Template Method | techo-receipts | `src/pdf/receiptDocumentTemplate.js` | `ReceiptDocumentTemplate` |
| Template Method | techo-receipts | `src/pdf/paymentReceiptTemplate.js` | `PaymentReceiptTemplate` |
| Circuit Breaker | techo-portal-api | `src/main/java/co/techo/portal/upstream/UpstreamClient.java` | `UpstreamClient`, `CircuitBreaker` |
| Circuit Breaker | techo-admin-api | `src/main/java/co/techo/adminapi/contracts/ContractsReads.java` | `ContractsReads`, `CircuitBreaker` |
| Circuit Breaker | techo-contracts | `src/main/java/co/techo/contracts/outbox/publisher/ResilientEventPublisher.java` | `ResilientEventPublisher`, `CircuitBreaker` |
| Circuit Breaker | techo-payments | `src/contracts/http-lease-directory.ts` | `HttpLeaseDirectory`, `circuitBreaker` |
| Circuit Breaker | techo-maintenance | `src/main/java/co/techo/maintenance/lease/ContractsLeaseDirectory.java` | `ContractsLeaseDirectory`, `CircuitBreaker` |
| Circuit Breaker | techo-notifications | `src/resilience/policies.js` | `createDependencyPolicy` |
| Retry | techo-portal-api | `src/main/java/co/techo/portal/upstream/UpstreamConfiguration.java` | `retryRegistry` |
| Retry | techo-admin-api | `src/main/java/co/techo/adminapi/contracts/ContractsReads.java` | `ContractsReads`, `Retry` |
| Retry | techo-contracts | `src/main/java/co/techo/contracts/storage/S3ObjectStorage.java` | `S3ObjectStorage`, `Retry` |
| Retry | techo-payments | `src/contracts/http-lease-directory.ts` | `HttpLeaseDirectory`, `ExponentialBackoff` |
| Retry | techo-maintenance | `src/main/java/co/techo/maintenance/lease/ContractsResilienceConfiguration.java` | `retryRegistry` |
| Retry | techo-notifications | `src/resilience/policies.js` | `createDependencyPolicy` |
| Transactional Outbox | techo-contracts | `src/main/java/co/techo/contracts/outbox/Outbox.java` | `Outbox` |
| Transactional Outbox | techo-contracts | `src/main/java/co/techo/contracts/outbox/OutboxRelay.java` | `OutboxRelay` |
| Transactional Outbox | techo-payments | `src/messaging/postgres-outbox-repository.ts` | `PostgresOutboxRepository` |
| Transactional Outbox | techo-payments | `src/messaging/outbox-relay.ts` | `OutboxRelay` |
| Transactional Outbox | techo-maintenance | `src/main/java/co/techo/maintenance/outbox/Outbox.java` | `Outbox` |
| Transactional Outbox | techo-maintenance | `src/main/java/co/techo/maintenance/outbox/OutboxRelay.java` | `OutboxRelay` |
| Database per Service | techo-db | `scripts/migrate` | `flyway` |
| Database per Service | techo-dev | `images/postgres/initdb/10-techo.sh` | `notifications` |
| Puertos y adaptadores, incluida la identidad | techo-portal-api | `src/main/java/co/techo/portal/identity/IdentityResolver.java` | `IdentityResolver` |
| Puertos y adaptadores, incluida la identidad | techo-portal-api | `src/main/java/co/techo/portal/identity/alb/AlbOidcIdentityResolver.java` | `AlbOidcIdentityResolver` |
| Puertos y adaptadores, incluida la identidad | techo-admin-api | `src/main/java/co/techo/adminapi/identity/IdentityProvider.java` | `IdentityProvider` |
| Puertos y adaptadores, incluida la identidad | techo-java-commons | `src/main/java/co/techo/commons/events/EventPublisher.java` | `EventPublisher` |
| Autenticación en la entrada | techo-dev | `images/caddy/Caddyfile` | `strip_identity`, `forward_auth` |
| Idempotent Consumer | techo-payments | `src/messaging/postgres-processed-event-repository.ts` | `PostgresProcessedEventRepository`, `claim` |
| Idempotent Consumer | techo-notifications | `src/notifications/notificationHandler.js` | `createNotificationHandler` |
| Idempotent Consumer | techo-notifications | `src/persistence/processedEvents.js` | `createProcessedEventStore` |
| Receptor idempotente por HTTP | techo-payments | `src/payments/idempotency.ts` | `readIdempotencyKey`, `hashRequest` |
| Dead Letter Queue | techo-dev | `images/queue/elasticmq.conf` | `deadLettersQueue` |
| Dead Letter Queue | techo-notifications | `src/events/consumer.js` | `processMessage` |
| Log Aggregation | techo-dev | `images/alloy/config.alloy` | `loki` |

## Lo que no declaramos

| Nombre | Cómo lo tratamos | Referencias |
| --- | --- | --- |
| Sidecar | no está implementado ni planeado: un colector de logs único para todos los contenedores no es un sidecar, porque el patrón pone uno por instancia y con su mismo ciclo de vida | [MS-SIDECAR](https://microservices.io/patterns/deployment/sidecar.html) y [AZURE-SIDECAR](https://learn.microsoft.com/en-us/azure/architecture/patterns/sidecar) |
| Strangler Fig | no está implementado: es un patrón de migración y Techo no reemplaza ningún sistema; solo es una opción de evolución en el [ADR 0001](arquitectura/adr/0001-microservicios.md) | [FOWLER-STRANGLER](https://martinfowler.com/bliki/StranglerFigApplication.html) y [MS-STRANGLER](https://microservices.io/patterns/refactoring/strangler-application.html) |
| Repository | no es un patrón GoF: su fuente lo sitúa en Patterns of Enterprise Application Architecture | [POEAA-REPOSITORY](https://martinfowler.com/eaaCatalog/repository.html); [GOF-LIBRO](https://www.informit.com/store/design-patterns-elements-of-reusable-object-oriented-9780201633610) solo confirma que GoF tiene 23 patrones, no sus nombres |
| Unit of Work | no es un patrón GoF; cuando lo aporta un ORM, es del framework | [POEAA-UOW](https://martinfowler.com/eaaCatalog/unitOfWork.html) |
| Fábrica simple | no es un patrón GoF ni equivale a Factory Method o Abstract Factory | [GOF-FACTORIES](https://refactoring.guru/design-patterns/factory-comparison) y [DP-FACTORY](arquitectura/referencias.md#25-decisiones-propias-del-proyecto) |
| Facade por agrupar | una API no es una fachada solo por agrupar servicios: la fuente la define sobre bibliotecas, frameworks y conjuntos de clases. Por eso la tabla señala clases concretas | [GOF-FACADE](https://refactoring.guru/design-patterns/facade) |
