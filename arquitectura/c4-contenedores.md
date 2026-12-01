# C4: contenedores

Los contenedores de Techo se muestran en tres vistas: peticiones, eventos y archivos, y observabilidad.

Lo construido corre en local con `techo-dev`, también las funciones `reminders` y `receipts`. Con borde punteado va lo que solo está escrito en Terraform y no se ha aplicado: la programación diaria de `reminders` en EventBridge. Nada de AWS se ha creado ni probado. Lo que hay dentro de cada API y servicio está en los [diagramas de componentes](c4/README.md).

## Peticiones, identidad y datos

```mermaid
flowchart TB
    person(["Personas<br/>[Navegador]"])
    telegram["Telegram<br/>[Sistema externo]"]
    mail["Correo<br/>[Sistema externo]"]

    subgraph techo["Techo"]
        edge["Entrada<br/>[Caddy en local, ALB en AWS]"]
        authelia["authelia<br/>[Identidad OIDC y 2FA]"]
        lldap["lldap<br/>[Directorio de usuarios]"]
        web["web<br/>[React y Vite]"]
        console["admin<br/>[Angular]"]
        portalApi["portal-api<br/>[Spring Boot, adaptador de identidad]"]
        adminApi["admin-api<br/>[Quarkus, adaptador de identidad]"]
        leases["contracts<br/>[Quarkus]"]
        payments["payments<br/>[NestJS]"]
        maintenance["maintenance<br/>[Spring Boot]"]
        bot["bot<br/>[Python]"]
        notifications["notifications<br/>[Node y Express]"]
        migrations["migrations<br/>[Flyway]"]
        database[("postgres<br/>[Un esquema por servicio]")]
    end

    person -->|"HTTPS"| edge
    edge -->|"Verifica la identidad"| authelia
    authelia -->|"LDAP"| lldap
    edge -->|"portal"| web
    edge -->|"admin"| console
    edge -->|"/api del portal"| portalApi
    edge -->|"/api de la consola"| adminApi
    adminApi -->|"GraphQL de usuarios"| lldap
    portalApi -->|"REST con Remote-*"| leases
    portalApi -->|"REST con Remote-*"| payments
    portalApi -->|"REST con Remote-*"| maintenance
    payments -->|"REST, contratos activos"| leases
    maintenance -->|"REST, contrato activo"| leases
    portalApi -->|"POST /link-codes"| bot
    adminApi -->|"REST con Remote-*"| leases
    adminApi -->|"REST con Remote-*"| payments
    adminApi -->|"REST con Remote-*"| maintenance
    telegram <-->|"Mensajes"| bot
    bot -->|"REST con X-Api-Key por la red interna"| portalApi
    notifications -->|"POST /messages"| bot
    notifications -->|"SMTP"| mail
    notifications -->|"GraphQL, nombre y correo"| lldap
    leases -->|"esquema contracts"| database
    payments -->|"esquema payments"| database
    maintenance -->|"esquema maintenance"| database
    bot -->|"esquema bot"| database
    notifications -->|"esquema notifications"| database
    migrations -->|"Crea las tablas"| database
```

La identidad llega distinta en cada ambiente. Con `IDENTITY_PROVIDER` en `gateway-headers`, las APIs confían en las cabeceras `Remote-*` que pone Caddy. Con `alb-oidc`, ignoran las que lleguen y validan el token firmado del ALB, que tiene las reglas `alb-portal` y `alb-admin`: comprueban la firma, `signer`, `iss`, `client` y el vencimiento, y toman el `uid` de `preferred_username`. El ALB responde 404 a `/api/bot/*` y el bot llega a `portal-api` sin pasar por él. El [ADR 0005](adr/0005-forward-auth-local-alb-oidc-y-adaptador-de-identidad.md) recoge sus costos.

En local, Caddy entrega los fronts desde `web` y `admin`.

## Eventos y archivos

```mermaid
flowchart LR
    person(["Personas<br/>[Navegador]"])
    schedule["Programación diaria<br/>[Regla de EventBridge en techo-infra, sin aplicar]"]
    trigger(["Disparo manual<br/>[POST /invoke en el puerto 8401, solo en local]"])

    subgraph techo["Techo"]
        leases["contracts"]
        payments["payments"]
        maintenance["maintenance"]
        reminders["reminders<br/>[Función Python, servidor local en el puerto 8401]"]
        receipts["receipts<br/>[Función Node, servidor local en el puerto 8402]"]
        notifications["notifications"]
        notificationQueue[["techo-notification-events<br/>[Cola]"]]
        requestQueue[["techo-receipt-requests<br/>[Cola]"]]
        resultQueue[["techo-receipt-results<br/>[Cola]"]]
        bot["bot"]
        files[("techo-files<br/>[API S3]")]
    end

    schedule -->|"Dispara, en AWS"| reminders
    trigger -->|"Dispara, en local"| reminders
    reminders -->|"REST, GET /invoices por vencer"| payments
    leases -->|"lease.created"| notificationQueue
    payments -->|"invoice, payment y receipt.ready"| notificationQueue
    maintenance -->|"eventos de maintenance"| notificationQueue
    reminders -->|"rent.reminder-due, directo"| notificationQueue
    notificationQueue -->|"Consume"| notifications
    payments -->|"receipt.requested"| requestQueue
    requestQueue -->|"Consume"| receipts
    receipts -->|"receipt.generated o receipt.failed, directo"| resultQueue
    resultQueue -->|"Consume"| payments
    leases -->|"units y leases"| files
    maintenance -->|"maintenance"| files
    receipts -->|"PDF en receipts/"| files
    payments -.->|"firma la descarga de receipts"| files
    person -->|"URL prefirmadas"| files
    bot -->|"Sube fotos con URL prefirmada"| files

    classDef pending fill:#ffffff,stroke:#666666,color:#000000,stroke-dasharray:6 4
    class schedule pending
```

Las flechas hacia las colas muestran el destino lógico. `contracts`, `payments` y `maintenance` publican desde su outbox; `reminders` y `receipts` publican directo. El camino físico cambia por ambiente, como explica el [ADR 0006](adr/0006-publicacion-sns-en-aws-y-rutas-en-local.md). Cada cola tiene su DLQ, en AWS también cada suscripción de SNS, y la entrega puede repetirse o llegar desordenada.

En local la saga del recibo termina: `payments` envía `receipt.requested`, `receipts` guarda el PDF en `receipts/{paymentId}.pdf` y responde `receipt.generated` o `receipt.failed`, `payments` pasa el recibo de `REQUESTED` a `READY` y sale `receipt.ready`, que `notifications` convierte en correo. Sin `receipts` levantada el recibo se queda en `REQUESTED`. `reminders` no se programa solo en local: sale un `rent.reminder-due` por cada cuenta que vence en los próximos 5 días cuando alguien llama a `POST /invoke`, y `smoke` lo llama una vez por corrida.

La regla diaria de EventBridge y la lectura de la cola por `receipts` en AWS están definidas en `techo-infra`, que solo se valida. No se ha probado SNS, EventBridge ni Lambda de verdad.

## Observabilidad en local

```mermaid
flowchart LR
    subgraph techo["Techo"]
        services["Servicios<br/>[health y metrics]"]
        alloy["alloy<br/>[Recepción de logs]"]
        prometheus["prometheus<br/>[Métricas]"]
        loki["loki<br/>[Logs]"]
        grafana["grafana<br/>[Tableros]"]
        database[("postgres")]
    end

    prometheus -->|"Lee /metrics"| services
    services -->|"Logs del contenedor, por syslog UDP"| alloy
    alloy -->|"Envía"| loki
    grafana -->|"Consulta"| prometheus
    grafana -->|"Consulta"| loki
    grafana -->|"Solo lectura con grafana_reader"| database
```

Prometheus lee además las métricas de varias piezas de infraestructura. [api.md](../contratos/api.md), sección Observabilidad común, pide una línea en JSON por petición a cada servicio HTTP y los contadores del outbox a los que tienen uno. `portal-api`, `bot` y `notifications` todavía no cumplen del todo el registro por petición, como dicen sus notas en el brain.

## Equivalencias entre ambientes

Esta tabla resume el despliegue. En AWS se prevén los ambientes `dev`, `staging` y `prod`. El respaldo de cada fila está en [Infraestructura](infraestructura.md). Según la guía enlazada desde [C4-DIAGRAMAS](https://c4model.com/diagrams), un diagrama de contenedores cuenta muy poco del despliegue, que se muestra mejor en un diagrama de despliegue por ambiente; ese todavía no existe.

La columna local está construida. La de AWS está escrita en Terraform y validada, pero no se ha creado ni probado.

| Pieza | Local | AWS, como referencia sin desplegar |
| --- | --- | --- |
| Entrada e identidad | Caddy con forward auth y `gateway-headers` | ALB con `authenticate-oidc` y `alb-oidc` |
| Authelia y lldap | Docker Compose | servicios en ECS; lldap sin publicar |
| Fronts | contenedores `web` y `admin` | S3 con CloudFront, que reenvía `/api/*` y `/oauth2/*` al ALB |
| APIs y servicios | Docker Compose | ECS Fargate, con una sola plantilla de task definition |
| Funciones | servidores HTTP en contenedores del perfil `integrations`: `reminders` en el puerto 8401, que se dispara con `POST /invoke`, y `receipts` en el 8402, que consume la cola | Lambda: `reminders` con una regla diaria de EventBridge y `receipts` leyendo `techo-receipt-requests` |
| Base de datos | contenedor de Postgres | RDS Postgres |
| Colas y reparto | ElasticMQ con tabla de rutas | SQS con fan-out desde SNS, con DLQ por cola y por suscripción |
| Archivos | SeaweedFS | S3 |
| Correo | Mailpit | SMTP de Amazon SES |
| Secretos | variables y secretos de Compose | Secrets Manager |
| Observabilidad | Prometheus, Loki y Grafana | CloudWatch y Amazon Managed Grafana |

En AWS no se aplica nada: la infraestructura solo se formatea y se valida.
