# C4: componentes de payments

`payments` lleva las cuentas de cobro, los pagos simulados, la mora y los recibos. Los módulos cuelgan de `services/techo-payments/src/`.

## API y casos de uso

```mermaid
flowchart TB
    apis(["portal-api y admin-api"])
    leasesService(["contracts"])
    remindersFunction(["reminders<br/>[función]"])

    subgraph payments["payments"]
        invoicesApi["InvoicesController<br/>[invoices]"]
        paymentsApi["PaymentsController<br/>[payments]"]
        receiptsApi["ReceiptsController<br/>[receipts]"]
        otherApi["BalancesController, LateFeeRatesController<br/>[invoices y late-fees]"]

        generation["InvoiceGenerationService<br/>[invoices]"]
        evaluation["OverdueEvaluationService<br/>[invoices]"]
        register["RegisterPaymentService<br/>[payments, primer paso de la saga]"]
        idempotency["readIdempotencyKey, hashRequest<br/>[payments]"]
        receipts["ReceiptService<br/>[receipts]"]
        results["ReceiptResultsHandler<br/>[receipts, cierre de la saga]"]
        again["requestReceiptAgain<br/>[receipts, reintento]"]

        builder["InvoiceBuilder<br/>[invoices, Builder]"]
        invoice["Invoice<br/>[invoices]"]
        arrears["arrearsPeriods<br/>[late-fees, tramos de mora]"]
        strategy["selectLateFeeStrategy, LateFeeStrategy, ProratedMonthlyRateStrategy, NoLateFeeStrategy<br/>[late-fees, Strategy]"]
        receipt["Receipt<br/>[receipts]"]
        directory["LeaseDirectory<br/>[contracts]"]
        httpDirectory["HttpLeaseDirectory<br/>[contracts, Circuit Breaker y Retry]"]
    end

    apis -->|"REST"| invoicesApi
    apis -->|"REST"| paymentsApi
    apis -->|"REST"| receiptsApi
    apis -->|"REST"| otherApi
    remindersFunction -->|"REST, GET /invoices con dueWithinDays"| invoicesApi
    invoicesApi --> generation
    invoicesApi --> evaluation
    paymentsApi --> register
    paymentsApi --> idempotency
    receiptsApi --> receipts
    generation --> builder
    generation --> directory
    builder --> invoice
    evaluation --> strategy
    invoice --> strategy
    invoice --> arrears
    register --> idempotency
    register --> receipt
    results --> receipt
    results --> again
    receipts --> again
    httpDirectory -.-> directory
    httpDirectory -->|"REST"| leasesService
```

## Persistencia, mensajería y archivos

```mermaid
flowchart TB
    subgraph payments["payments"]
        useCases["InvoiceGenerationService, OverdueEvaluationService, RegisterPaymentService, ReceiptService, ReceiptResultsHandler<br/>[casos de uso]"]
        transactions["TransactionRunner, UnitOfWork<br/>[persistence, Unit of Work]"]
        runner["PostgresTransactionRunner<br/>[persistence]"]
        tracker["ChangeTracker<br/>[persistence]"]
        repositories["InvoiceRepository, PaymentRepository, ReceiptRepository, LateFeeRateRepository, OutboxRepository, ProcessedEventRepository<br/>[Repository]"]
        postgresRepositories["PostgresInvoiceRepository, PostgresPaymentRepository, PostgresReceiptRepository, PostgresLateFeeRateRepository, PostgresOutboxRepository, PostgresProcessedEventRepository<br/>[SQL]"]
        loop["BackgroundLoop<br/>[messaging]"]
        relay["OutboxRelay<br/>[messaging]"]
        consumer["SqsConsumer<br/>[messaging]"]
        results["ReceiptResultsHandler<br/>[receipts, Idempotent Consumer]"]
        publisher["EventPublisher<br/>[messaging]"]
        publishers["SqsRoutesEventPublisher, SnsEventPublisher<br/>[messaging]"]
        receipts["ReceiptService<br/>[receipts]"]
        links["ReceiptLinks<br/>[receipts]"]
        s3Links["S3ReceiptLinks<br/>[receipts]"]
    end

    database[("postgres, esquema payments")]
    outgoing[["techo-notification-events y techo-receipt-requests"]]
    incoming[["techo-receipt-results"]]
    files(["API S3, payments solo firma la URL de descarga"])
    receiptsFunction(["receipts<br/>[función]"])

    useCases --> transactions
    transactions --> repositories
    runner -.-> transactions
    runner --> tracker
    runner --> postgresRepositories
    postgresRepositories -.-> repositories
    postgresRepositories --> tracker
    tracker --> database
    loop ==> relay
    relay --> transactions
    relay --> publisher
    publishers -.-> publisher
    publishers --> outgoing
    outgoing -->|"receipt.requested"| receiptsFunction
    receiptsFunction -->|"receipt.generated o receipt.failed"| incoming
    receiptsFunction -->|"PDF en receipts/"| files
    incoming --> consumer
    consumer ==> results
    receipts --> links
    s3Links -.-> links
    s3Links --> files
```

En local la saga del recibo termina. `OutboxRelay` envía `receipt.requested` a `techo-receipt-requests`; la función `receipts` lo consume, guarda el PDF en `receipts/{paymentId}.pdf` y envía `receipt.generated` o `receipt.failed` a `techo-receipt-results`. `SqsConsumer` entrega el resultado a `ReceiptResultsHandler`, que pasa el recibo de `REQUESTED` a `READY` y deja `receipt.ready` en el outbox. Con `receipt.failed` el recibo se solicita otra vez hasta la tercera y luego queda `FAILED`. Sin `receipts` levantada el recibo se queda en `REQUESTED`.

`reminders` solo lee: pide a `invoices` las cuentas con saldo que vencen en `dueWithinDays` y publica `rent.reminder-due` directo, sin pasar por este outbox.

`SnsEventPublisher` solo se probó con dobles.
