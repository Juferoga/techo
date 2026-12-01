# C4: componentes de portal-api

`portal-api` autentica, autoriza por grupo y por dueño y arma las respuestas del portal y del bot. No tiene base de datos. Los paquetes cuelgan de `services/techo-portal-api/src/main/java/co/techo/portal/`.

## Entrada, identidad y autorización

```mermaid
flowchart TB
    edge(["Caddy, o ALB en AWS"])
    bot(["bot"])

    subgraph portalApi["portal-api"]
        correlation["CorrelationFilter<br/>[web]"]
        access["AccessInterceptor<br/>[access, negado por defecto]"]
        annotations["PortalAccess, BotAccess, PublicAccess<br/>[access]"]
        configuration["IdentityConfiguration<br/>[identity]"]
        resolver["IdentityResolver<br/>[identity]"]
        gatewayHeaders["GatewayHeadersIdentityResolver<br/>[identity]"]
        albResolver["AlbOidcIdentityResolver<br/>[identity.alb]"]
        verifier["AlbTokenVerifier<br/>[identity.alb]"]
        keySource["AlbPublicKeySource<br/>[identity.alb]"]
        keys["CachingAlbPublicKeySource, HttpAlbPublicKeySource<br/>[identity.alb]"]
        botAuthenticator["BotAuthenticator, ApiKeyVerifier<br/>[identity]"]
        caller["Caller, Owned, Party<br/>[access, regla de dueño]"]
    end

    edge -->|"/api sin el prefijo"| correlation
    bot -->|"/bot con X-Api-Key"| correlation
    access --> annotations
    access --> resolver
    access --> botAuthenticator
    access --> caller
    configuration --> gatewayHeaders
    configuration --> albResolver
    configuration --> botAuthenticator
    gatewayHeaders -.-> resolver
    albResolver -.-> resolver
    albResolver --> verifier
    verifier --> keySource
    keys -.-> keySource
```

## Casos de uso y salidas

```mermaid
flowchart TB
    subgraph portalApi["portal-api"]
        homeApi["HomeController<br/>[home]"]
        domainApi["LeaseController, InvoiceController, PaymentController, MaintenanceController, UploadController<br/>[leases, invoices, payments, maintenance y uploads]"]
        botApi["BotController<br/>[bot]"]
        telegramApi["TelegramLinkController<br/>[telegram]"]
        home["HomeService<br/>[home, Facade]"]
        leases["LeaseService<br/>[leases]"]
        invoices["InvoiceService<br/>[invoices]"]
        payments["PaymentService<br/>[payments]"]
        maintenance["MaintenanceService<br/>[maintenance]"]
        uploads["UploadService<br/>[uploads]"]
        listing["OwnedListing<br/>[access, falla cerrado]"]
        locations["UnitDirectory, ExpiringCache<br/>[units, degradación]"]
        contractsGateway["ContractsGateway, UnitsGateway<br/>[leases y units]"]
        paymentsGateway["PaymentsGateway<br/>[payments]"]
        maintenanceGateway["MaintenanceGateway<br/>[maintenance]"]
        botGateway["BotGateway<br/>[telegram]"]
        upstream["UpstreamClient, UpstreamRequest<br/>[upstream]"]
        resilience["UpstreamConfiguration<br/>[upstream, Circuit Breaker y Retry]"]
        transport["HttpTransport<br/>[upstream]"]
    end

    contractsService(["contracts"])
    paymentsService(["payments"])
    maintenanceService(["maintenance"])
    botService(["bot"])

    homeApi --> home
    domainApi --> leases
    domainApi --> invoices
    domainApi --> payments
    domainApi --> maintenance
    domainApi --> uploads
    botApi --> leases
    botApi --> payments
    botApi --> maintenance
    botApi --> uploads
    telegramApi --> botGateway
    home --> leases
    home --> invoices
    home --> payments
    home --> maintenance
    leases --> listing
    invoices --> listing
    maintenance --> listing
    maintenance --> leases
    maintenance --> locations
    uploads --> maintenanceGateway
    leases --> contractsGateway
    locations --> contractsGateway
    invoices --> paymentsGateway
    payments --> paymentsGateway
    maintenance --> maintenanceGateway
    contractsGateway --> upstream
    paymentsGateway --> upstream
    maintenanceGateway --> upstream
    botGateway --> upstream
    resilience ==> upstream
    upstream --> transport
    upstream -->|"REST"| contractsService
    upstream -->|"REST"| paymentsService
    upstream -->|"REST"| maintenanceService
    upstream -->|"POST /link-codes"| botService
```

`AlbOidcIdentityResolver` solo se probó con llaves y tokens propios, no contra un ALB real.
