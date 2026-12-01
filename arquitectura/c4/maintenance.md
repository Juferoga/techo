# C4: componentes de maintenance

`maintenance` lleva las solicitudes de mantenimiento y sus fotos. Los paquetes cuelgan de `services/techo-maintenance/src/main/java/co/techo/maintenance/`.

```mermaid
flowchart TB
    apis(["portal-api y admin-api"])
    leasesService(["contracts"])

    subgraph maintenance["maintenance"]
        requestApi["RequestController<br/>[request]"]
        attachmentApi["AttachmentController<br/>[attachment]"]
        requestPresenter["RequestPresenter<br/>[request]"]
        attachmentPresenter["AttachmentPresenter<br/>[attachment]"]
        requests["RequestService<br/>[request]"]
        attachments["AttachmentService<br/>[attachment]"]
        attachment["Attachment<br/>[attachment, solicitud y creador]"]
        request["MaintenanceRequest, RequestStatus<br/>[request]"]
        states["RequestState, OpenState, AssignedState, InProgressState, ClosedState, CancelledState<br/>[request, State]"]
        repositories["RequestRepository, StatusHistoryRepository, AttachmentRepository, OutboxRepository<br/>[Repository]"]
        jpa["JpaRequestRepository, JpaStatusHistoryRepository, JpaAttachmentRepository, JpaOutboxRepository<br/>[JPA]"]
        unitOfWork["UnitOfWork<br/>[shared]"]
        transactional["TransactionalUnitOfWork<br/>[shared]"]
        directory["LeaseDirectory<br/>[lease]"]
        contractsDirectory["ContractsLeaseDirectory<br/>[lease, Circuit Breaker y Retry]"]
        storage["FileStorage<br/>[attachment]"]
        s3Storage["S3FileStorage<br/>[attachment]"]
        outbox["Outbox<br/>[outbox]"]
        schedule["OutboxSchedule<br/>[outbox]"]
        relay["OutboxRelay<br/>[outbox]"]
        configuration["PublisherConfiguration<br/>[outbox]"]
        publishers["SqsRoutesEventPublisher, SnsEventPublisher<br/>[outbox]"]
        port{{"EventPublisher de techo-java-commons"}}
    end

    database[("postgres, esquema maintenance")]
    queue[["techo-notification-events"]]
    files(["API S3, bucket techo-files"])

    apis -->|"REST"| requestApi
    apis -->|"REST"| attachmentApi
    requestApi --> requests
    requestApi --> requestPresenter
    requestPresenter --> attachmentPresenter
    attachmentApi --> attachments
    attachmentApi --> attachmentPresenter
    attachmentPresenter --> storage
    requests --> request
    request --> states
    requests --> directory
    requests --> outbox
    requests --> repositories
    requests --> unitOfWork
    attachments --> attachment
    attachments --> repositories
    attachments --> unitOfWork
    attachments --> storage
    jpa -.-> repositories
    jpa --> database
    transactional -.-> unitOfWork
    contractsDirectory -.-> directory
    contractsDirectory -->|"REST"| leasesService
    s3Storage -.-> storage
    s3Storage --> files
    outbox --> repositories
    schedule --> relay
    relay --> repositories
    relay --> unitOfWork
    relay --> port
    configuration --> publishers
    publishers -.-> port
    publishers --> queue
```

Los registros del Circuit Breaker y del Retry se configuran aparte, en `ContractsResilienceConfiguration`. `SnsEventPublisher` publica en SNS cuando `EVENT_PUBLISHER` es `sns`; solo se probó con dobles. La flecha a la cola es el camino local.
