# Decisiones de infraestructura

Cada fila cita la [bibliografía verificada](referencias.md) o dice "Decisión propia del proyecto". Una cita respalda solo lo que la fuente dice. El entorno local de la primera tabla está en `techo-dev`, con las funciones `reminders` y `receipts`. Lo de AWS está escrito en Terraform en `techo-infra` y `techo-monitoring`, que solo se formatea y se valida: no se aplica nada en AWS ni se ha probado ahí. La promoción de imágenes tampoco está implementada.

## Entorno local

| Decisión | Respaldo y matices |
| --- | --- |
| Compose sin bind mounts, puertos en `127.0.0.1` y el código en la misma máquina que Docker | Decisión propia del proyecto ([ADR 0008](adr/0008-computo-en-una-sola-maquina.md)). Apoyo parcial: [DOCKER-BIND-MOUNTS](https://docs.docker.com/engine/storage/bind-mounts/) y [DOCKER-PUERTOS](https://docs.docker.com/engine/network/port-publishing/). Matiz: la segunda advierte que antes de Docker 28.0.0 otros equipos del mismo segmento de red podían llegar a esos puertos |
| Imágenes con versión exacta y nunca `latest` | Decisión propia del proyecto. Matiz: [DOCKER-DIGEST](https://docs.docker.com/reference/cli/docker/image/pull/) advierte que solo el digest fija el contenido, porque un tag puede cambiar |
| Caddy como entrada, con forward auth contra Authelia | [CADDY-FORWARD-AUTH](https://caddyserver.com/docs/caddyfile/directives/forward_auth) y [AUTHELIA-CADDY](https://www.authelia.com/integration/proxies/caddy/) |
| Caddy en una versión posterior a los avisos que afectan a `forward_auth` | [CADDY-CVE-COPIA](https://github.com/caddyserver/caddy/security/advisories/GHSA-7r4p-vjf4-gxv4), [CADDY-CVE-FASTCGI](https://github.com/caddyserver/caddy/security/advisories/GHSA-f59h-q822-g45g) y [CADDY-AVISO-CONEXION](https://github.com/caddyserver/caddy/security/advisories/GHSA-6365-7ppr-5r92). Hay que revisar [CADDY-AVISOS](https://github.com/caddyserver/caddy/security/advisories) al cambiar de versión |
| Directorio de usuarios en lldap | [AUTHELIA-LLDAP](https://www.authelia.com/integration/ldap/lldap/) y [LLDAP-REPO](https://github.com/lldap/lldap). Matiz: no es un servidor LDAP completo |
| Postgres con un esquema y un usuario por servicio | [DP-ESQUEMA](referencias.md#25-decisiones-propias-del-proyecto) y [PG-ESQUEMAS](https://www.postgresql.org/docs/current/ddl-schemas.html). Matiz: [AWS-WA-ACOPLAMIENTO](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp02.html) desaconseja compartir base ([ADR 0004](adr/0004-esquema-por-servicio.md)) |
| Migraciones en un servicio aparte de las aplicaciones | Decisión propia del proyecto. Matiz: [FLYWAY-MIGRACIONES](https://documentation.red-gate.com/flyway/flyway-concepts/migrations) sugiere migrar al arrancar la aplicación |
| Una carpeta `db/migrations/<esquema>/` con su tabla de historial por esquema y las reversas aparte en `db/rollback/<esquema>/`, que corre un script propio | Decisión propia del proyecto ([ADR 0004](adr/0004-esquema-por-servicio.md)). Apoyo: [FLYWAY-HISTORIAL](https://documentation.red-gate.com/fd/flyway-schema-history-table-273973417.html) y [FLYWAY-UNDO](https://documentation.red-gate.com/flyway/reference/commands/undo), que marca la reversa como función de Flyway Teams |
| ElasticMQ como API de SQS y tabla de rutas para repartir | Decisión propia del proyecto. [ELASTICMQ-REPO](https://github.com/softwaremill/elasticmq) describe su interfaz compatible. Matiz: es un subconjunto y no es SQS |
| SeaweedFS como API de S3 | [DP-S3-LOCAL](referencias.md#25-decisiones-propias-del-proyecto) y [SEAWEED-S3](https://github.com/seaweedfs/seaweedfs/wiki/Amazon-S3-API). Matiz: la compatibilidad no es total |
| Mailpit para el correo | Decisión propia del proyecto |
| Logs centralizados en Loki | [MS-LOGS](https://microservices.io/patterns/observability/application-logging.html) y [LOKI-VISION](https://grafana.com/docs/loki/latest/get-started/overview/). Matiz: un volumen alto pide bastante infraestructura |
| Alloy como colector, y no Promtail | [LOKI-ALLOY](https://grafana.com/docs/loki/latest/send-data/alloy/) y [LOKI-PROMTAIL](https://grafana.com/docs/loki/latest/send-data/promtail/) |
| Logs hacia Alloy por syslog UDP, sin montar el socket de Docker | Decisión propia del proyecto. [DOCKER-SYSLOG](https://docs.docker.com/engine/logging/drivers/syslog/) admite UDP. UDP puede perder registros a cambio de que la caída del colector no impida arrancar. [ALLOY-DOCKER](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.docker/) describe la lectura por el daemon de Docker, que no usamos |
| Métricas con Prometheus en `/metrics` | [PROM-VISION](https://prometheus.io/docs/introduction/overview/). Matiz: no sirve cuando se necesita exactitud total |
| Tableros en Grafana, con login OIDC contra Authelia | Decisión propia del proyecto. Matiz: [AUTHELIA-OIDC](https://www.authelia.com/configuration/identity-providers/openid-connect/provider/) declara beta su rol de proveedor |

## AWS, como referencia sin desplegar

| Decisión | Respaldo y matices |
| --- | --- |
| No se aplica nada: solo `terraform fmt`, `init -backend=false` y `validate` | Decisión propia del proyecto. Esas validaciones no prueban que la infraestructura funcione |
| Ambientes `dev`, `staging` y `prod` | Decisión propia del proyecto |
| ALB con `authenticate-oidc`, con una regla `alb-portal` y otra `alb-admin` | [AWS-ALB-AUTH](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-authenticate-users.html) y [DP-AUTHELIA-ALB](referencias.md#25-decisiones-propias-del-proyecto). No se puede probar sin AWS y [AUTHELIA-OIDC](https://www.authelia.com/configuration/identity-providers/openid-connect/provider/) declara beta su proveedor |
| Las tareas de las APIs solo aceptan tráfico del grupo de seguridad del ALB; `portal-api` acepta además el del bot | [AWS-ALB-AUTH](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-authenticate-users.html) recomienda limitar los destinos al ALB. La excepción del bot es Decisión propia del proyecto y se aparta de esa recomendación |
| El ALB responde 404 a `/api/bot/*` y esas rutas exigen `X-Api-Key` | Decisión propia del proyecto |
| Las dos reglas piden `openid profile email groups` | [AWS-ALB-AUTH](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-authenticate-users.html): el alcance por defecto es `openid` |
| Cada API valida firma, `signer`, `iss`, `client` y el vencimiento de `x-amzn-oidc-data` | [AWS-ALB-AUTH](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-authenticate-users.html) describe la firma, `signer` y dónde vienen esos campos. Exigir `iss` y `client` es Decisión propia del proyecto |
| El `uid` se toma de `preferred_username` | [DP-UID](referencias.md#25-decisiones-propias-del-proyecto). Matiz: [AUTHELIA-CLAIMS](https://www.authelia.com/integration/openid-connect/openid-connect-1.0-claims/) desaconseja usarlo para identificar cuentas |
| Authelia y lldap como servicios en ECS; Authelia sin acción de autenticación en su subdominio y lldap sin publicar | Decisión propia del proyecto. [AWS-ALB-AUTH](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-authenticate-users.html) exige que el proveedor se resuelva en internet y tenga certificado público |
| CloudFront reenvía `/api/*` y `/oauth2/*` al ALB por 443 con todas las cabeceras, parámetros y cookies, y sin caché | [AWS-ALB-AUTH](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-authenticate-users.html) pide reenviar todo y usar el 443. Matiz: admite dejar la caché si vence antes que la cookie; no usarla es Decisión propia del proyecto |
| Fronts en S3 con CloudFront | Decisión propia del proyecto |
| APIs, servicios, bot y notificaciones en ECS Fargate | Decisión propia del proyecto. Los contratos fijan ECS, no Fargate |
| Una sola plantilla de task definition, `modules/servicio-ecs/task-definition.json.tftpl` en `techo-infra`, que se completa con variables por servicio y por ambiente; los repos de aplicación no guardan las suyas | Decisión propia del proyecto. [TF-TEMPLATEFILE](https://developer.hashicorp.com/terraform/language/functions/templatefile) describe cómo se renderiza una plantilla con variables. Costo: un cambio en la plantilla afecta a todos los servicios |
| `reminders` y `receipts` como funciones Lambda, con EventBridge para la programación diaria de `reminders` | Decisión propia del proyecto. El módulo `funciones` de `techo-infra` define la regla de EventBridge de `reminders` y la lectura de `techo-receipt-requests` por `receipts`; solo se validó con `terraform validate` |
| Postgres administrado en RDS | Decisión propia del proyecto. Una sola instancia hereda las reservas del [ADR 0004](adr/0004-esquema-por-servicio.md) |
| Tema SNS `techo-domain-events` y colas con filtro por `eventType` y entrega cruda | [SNS-FANOUT](https://docs.aws.amazon.com/sns/latest/dg/sns-sqs-as-subscriber.html), [SNS-ALCANCE](https://docs.aws.amazon.com/sns/latest/dg/sns-message-filtering-scope.html) y [SNS-RAW](https://docs.aws.amazon.com/sns/latest/dg/sns-large-payload-raw-message-delivery.html). Matiz: 10 atributos como máximo |
| Cada cola SQS estándar con su DLQ, `maxReceiveCount` 5 y retención de 14 días | [SQS-DLQ](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html) y [SQS-ESTANDAR](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues.html). Matices: puede duplicar y desordenar, y la DLQ debe retener más que la cola de origen |
| Cada suscripción de SNS con su DLQ | [SNS-DLQ](https://docs.aws.amazon.com/sns/latest/dg/sns-dead-letter-queues.html) |
| Archivos en S3 con URL prefirmadas | [S3-PREFIRMADAS](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html). Matiz: quien tenga la URL puede usarla hasta que venza |
| Correo por el SMTP de Amazon SES | Decisión propia del proyecto |
| Secretos en Secrets Manager | Decisión propia del proyecto. Los contratos no lo detallan |
| Observabilidad con CloudWatch y Amazon Managed Grafana | Decisión propia del proyecto. Los contratos no la detallan; la fuente de [ALLOY-DOCKER](https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.docker/) no cubre cómo recolectar en AWS |
| No se crea un API Gateway; los OpenAPI de las APIs de entrada viven en `infra/techo-infra/openapi/` como `portal-api.openapi.json` y `admin-api.openapi.json` | Decisión propia del proyecto |

## Terraform

La estructura de `techo-infra` y `techo-monitoring` es esta: en la raíz `main.tf`, `variables.tf`, `outputs.tf` y `versions.tf`; los módulos propios en `modules/<nombre>/` con `main.tf`, `variables.tf` y `outputs.tf`; y un `environments/<ambiente>.tfvars` para `dev`, `staging` y `prod`.

| Decisión | Respaldo y matices |
| --- | --- |
| `main.tf`, `variables.tf` y `outputs.tf` en la raíz y en cada módulo, con los módulos en `modules/` | [TF-ESTRUCTURA](https://developer.hashicorp.com/terraform/language/modules/develop/structure). Matiz: la guía piensa en módulos reutilizables y pide además README y licencia |
| Árbol de módulos plano | [TF-COMPOSICION](https://developer.hashicorp.com/terraform/language/modules/develop/composition) |
| `versions.tf` para las versiones de Terraform y de los proveedores | Decisión propia del proyecto. Matiz: [TF-ESTILO](https://developer.hashicorp.com/terraform/language/style) recomienda `terraform.tf` y un `providers.tf` |
| Un archivo `.tfvars` por ambiente, sin workspaces de la CLI | Decisión propia del proyecto. Matiz: [TF-WORKSPACES](https://developer.hashicorp.com/terraform/language/state/workspaces) desaconseja los workspaces cuando se necesitan credenciales y accesos separados |

## Integración y promoción

| Decisión | Respaldo y matices |
| --- | --- |
| Workflows reutilizables en `techo-ci` | [GH-REUSABLES](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows). Como los repos son privados, hay que habilitar a mano el acceso de Actions, según `ci.md` |
| El CI corre con `push` a `main`, tags `dev-v*`, `staging-v*` y `v*`, y todo `pull_request`; un tag solo verifica y no publica ni despliega | Decisión propia del proyecto ([ADR 0009](adr/0009-flujo-trunk-y-promocion-de-la-misma-imagen.md)) |
| La imagen de `main` se promueve sin reconstruir con los tags `dev-vX.Y.Z`, `staging-vX.Y.Z` y `vX.Y.Z` | [DP-PROMOCION](referencias.md#25-decisiones-propias-del-proyecto) y [12F-BUILD](https://12factor.net/build-release-run). Todavía no hay publicación ni promoción de imágenes |
