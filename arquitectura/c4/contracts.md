# C4: componentes de contracts

`contracts` guarda edificios, unidades y contratos, y emite `lease.created` desde su outbox. Los paquetes cuelgan de `services/techo-contracts/src/main/java/co/techo/contracts/`.

## API y dominio

```mermaid
flowchart TB
    apis(["portal-api y admin-api"])
    payments(["payments y maintenance"])

    subgraph contracts["contracts"]
        buildingApi["BuildingResource<br/>[building]"]
        unitApi["UnitResource, UnitPhotoResource<br/>[unit y unit.photo]"]
        leaseApi["LeaseResource, LeaseDocumentResource<br/>[lease y lease.document]"]
        ipcApi["IpcRateResource<br/>[ipc]"]
        expirationJob["LeaseExpirationJob<br/>[lease, al arrancar y cada hora]"]

        buildings["BuildingService<br/>[building]"]
        units["UnitService, UnitPhotoService<br/>[unit]"]
        leases["LeaseService, LeaseReader, LeaseDocumentService<br/>[lease]"]
        expiration["LeaseExpiration<br/>[lease]"]
        ipc["IpcRateService<br/>[ipc]"]

        leaseModel["Lease, LeaseStatus<br/>[lease]"]
        leaseStates["LeaseState, DraftLease, ActiveLease, TerminatedLease, ExpiredLease<br/>[lease.state, State]"]
        unitModel["RentalUnit, UnitStatus<br/>[unit]"]
        unitStates["UnitState, AvailableUnit, LeasedUnit, UnderRepairUnit<br/>[unit.state, State]"]
        increase["RentIncreaseStrategy, IpcRentIncreaseStrategy<br/>[lease.increase, Strategy]"]
        outbox["Outbox<br/>[outbox]"]
    end

    apis -->|"REST"| buildingApi
    apis -->|"REST"| unitApi
    apis -->|"REST"| leaseApi
    apis -->|"REST"| ipcApi
    payments -->|"REST, consulta de contratos"| leaseApi
    buildingApi --> buildings
    unitApi --> units
    leaseApi --> leases
    ipcApi --> ipc
    expirationJob --> expiration
    expiration --> leaseModel
    leases --> units
    leases --> leaseModel
    leases --> increase
    leases --> outbox
    leaseModel --> leaseStates
    leaseModel --> increase
    units --> unitModel
    unitModel --> unitStates
```

## Persistencia, eventos y archivos

```mermaid
flowchart TB
    subgraph contracts["contracts"]
        services["BuildingService, UnitService, UnitPhotoService, LeaseService, LeaseDocumentService, IpcRateService, LeaseExpiration<br/>[casos de uso]"]
        unitOfWork["UnitOfWork<br/>[platform]"]
        jtaUnitOfWork["JtaUnitOfWork, PersistenceFailures<br/>[platform]"]
        repositories["BuildingRepository, UnitRepository, UnitPhotoRepository, LeaseRepository, LeaseDocumentRepository, IpcRateRepository, OutboxRepository<br/>[Repository]"]
        jpa["JpaBuildingRepository, JpaUnitRepository, JpaUnitPhotoRepository, JpaLeaseRepository, JpaLeaseDocumentRepository, JpaIpcRateRepository, JpaOutboxRepository<br/>[JPA]"]
        outbox["Outbox<br/>[outbox]"]
        relayJob["OutboxRelayJob<br/>[outbox, cada 2 s]"]
        relay["OutboxRelay<br/>[outbox]"]
        resilient["ResilientEventPublisher<br/>[outbox.publisher, Circuit Breaker]"]
        factory["TransportFactory<br/>[outbox.publisher, fábrica simple]"]
        publishers["SqsRoutesPublisher, SnsPublisher<br/>[outbox.publisher]"]
        storage["ObjectStorage<br/>[storage]"]
        s3Storage["S3ObjectStorage<br/>[storage]"]
        port{{"EventPublisher de techo-java-commons"}}
    end

    database[("postgres, esquema contracts")]
    queue[["techo-notification-events"]]
    files(["API S3, bucket techo-files"])

    services --> unitOfWork
    services --> repositories
    services --> storage
    jtaUnitOfWork -.-> unitOfWork
    jpa -.-> repositories
    jpa --> database
    outbox --> repositories
    relayJob --> relay
    relay --> outbox
    relay --> unitOfWork
    relay --> port
    resilient -.-> port
    publishers -.-> port
    factory --> publishers
    publishers --> queue
    s3Storage -.-> storage
    s3Storage --> files
```

`SnsPublisher` publica en el tema de SNS cuando `EVENT_PUBLISHER` es `sns`; solo se probó con dobles. La flecha a la cola es el camino local.
