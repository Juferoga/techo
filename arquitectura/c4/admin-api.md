# C4: componentes de admin-api

`admin-api` es el backend de la consola: comprueba el grupo `admins`, reenvía a los servicios, arma el resumen y consulta lldap. No tiene base de datos. Los paquetes cuelgan de `services/techo-admin-api/src/main/java/co/techo/adminapi/`.

```mermaid
flowchart TB
    edge(["Caddy, o ALB en AWS"])

    subgraph adminApi["admin-api"]
        context["RequestContextFilter, CurrentRequest<br/>[web]"]
        authorization["AdminAuthorizationFilter<br/>[web, solo admins]"]
        factory["IdentityProviderFactory<br/>[identity, fábrica simple]"]
        identity["IdentityProvider<br/>[identity]"]
        gatewayHeaders["GatewayHeadersIdentityProvider<br/>[identity]"]
        alb["AlbOidcIdentityProvider<br/>[identity]"]
        keys["AlbPublicKeys<br/>[identity]"]
        httpKeys["HttpAlbPublicKeys<br/>[identity]"]
        session["SessionResource<br/>[session]"]
        dashboardApi["DashboardResource<br/>[dashboard]"]
        dashboard["DashboardService<br/>[dashboard]"]
        usersApi["UsersResource<br/>[users]"]
        directory["UserDirectory<br/>[users]"]
        lldapDirectory["LldapUserDirectory<br/>[users]"]
        lldapClient["LldapClient<br/>[users, Circuit Breaker y Retry]"]
        contractsApi["BuildingsResource, UnitsResource, LeasesResource, IpcRatesResource<br/>[contracts]"]
        paymentsApi["InvoicesResource, LateFeeRatesResource<br/>[payments]"]
        maintenanceApi["MaintenanceRequestsResource<br/>[maintenance]"]
        technicians["TechnicianVerifier<br/>[maintenance]"]
        contractsClients["ContractsReads, ContractsWrites<br/>[contracts]"]
        paymentsClients["PaymentsReads, PaymentsWrites<br/>[payments]"]
        maintenanceClients["MaintenanceReads, MaintenanceWrites<br/>[maintenance]"]
        responses["UpstreamResponses<br/>[upstream]"]
        headers["ServiceHeaders, TraceHeaders<br/>[upstream]"]
    end

    contractsService(["contracts"])
    paymentsService(["payments"])
    maintenanceService(["maintenance"])
    lldap(["lldap"])

    edge -->|"/api sin el prefijo"| context
    authorization --> context
    authorization --> identity
    factory --> gatewayHeaders
    factory --> alb
    factory --> httpKeys
    gatewayHeaders -.-> identity
    alb -.-> identity
    alb --> keys
    httpKeys -.-> keys
    session --> context
    dashboardApi --> dashboard
    dashboard --> contractsClients
    dashboard --> paymentsClients
    dashboard --> maintenanceClients
    usersApi --> directory
    lldapDirectory -.-> directory
    lldapDirectory --> lldapClient
    lldapClient -->|"GraphQL"| lldap
    contractsApi --> contractsClients
    contractsApi --> responses
    paymentsApi --> paymentsClients
    paymentsApi --> responses
    maintenanceApi --> maintenanceClients
    maintenanceApi --> technicians
    maintenanceApi --> responses
    technicians --> directory
    contractsClients --> headers
    paymentsClients --> headers
    maintenanceClients --> headers
    contractsClients -->|"REST"| contractsService
    paymentsClients -->|"REST"| paymentsService
    maintenanceClients -->|"REST"| maintenanceService
```

Antes de reenviar una asignación, `TechnicianVerifier` comprueba en el directorio que la persona exista y sea del grupo `tecnicos`; si no, la respuesta es 422 `TECHNICIAN_NOT_VALID`. `AlbOidcIdentityProvider` solo se probó con llaves y tokens propios.
