# Datos de cada evento

Todos viajan dentro del sobre de `mensajeria.md`. Identificadores como texto UUID, usuarios como `uid`, dinero en pesos enteros, fechas ISO 8601. Quien necesite el correo o el nombre de un usuario lo consulta en lldap: los eventos no los llevan.

| Evento | Campos de `data` |
| --- | --- |
| `lease.created` | `leaseId`, `unitId`, `tenantUserId`, `ownerUserId`, `rentAmount`, `startDate`, `endDate` |
| `invoice.issued`, `invoice.overdue` | `invoiceId`, `leaseId`, `tenantUserId`, `ownerUserId`, `period`, `totalAmount`, `dueDate` |
| `payment.registered` | `paymentId`, `invoiceId`, `tenantUserId`, `ownerUserId`, `amount`, `paidAt` |
| `receipt.requested` | `receiptId`, `receiptNumber`, `paymentId`, `invoiceId`, `tenantUserId`, `period`, `amount`, `paidAt`, `objectKey` |
| `receipt.generated` | `receiptId`, `paymentId`, `objectKey` |
| `receipt.failed` | `receiptId`, `paymentId`, `reason` |
| `receipt.ready` | `receiptId`, `receiptNumber`, `paymentId`, `tenantUserId`, `objectKey` |
| `maintenance.created`, `maintenance.assigned`, `maintenance.closed` | `maintenanceRequestId`, `unitId`, `tenantUserId`, `ownerUserId`, `technicianUserId` (nulo si no hay), `category`, `status` |
| `rent.reminder-due` | `invoiceId`, `tenantUserId`, `period`, `pendingAmount`, `dueDate`, `daysUntilDue` |

Cada evento empieza en `version` 1. Agregar un campo no cambia la versión; quitarlo o cambiar su significado sí.
