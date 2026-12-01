# Contrato HTTP

Complementa `api.md`. Cada servicio escribe su `openapi/openapi.yaml` (OpenAPI 3.0.3) a partir de esta tabla y debe coincidir con ella. Notación: `{...}` es el cuerpo o la respuesta; `?` marca un campo opcional; `Page<X>` es la forma paginada y acepta `page` y `size`. Las creaciones responden 201, `DELETE` responde 204 y lo demás 200, salvo que se diga otra cosa. Los nombres de estados y tipos son los de `modelo.md`.

## Quién autoriza

Los servicios confían en la red interna: reciben `Remote-User` para registrar quién actúa y aplican las reglas de dominio, pero no deciden por rol. `portal-api` y `admin-api` autorizan por grupo y por dueño del recurso. `portal-api` responde 404, no 403, ante un recurso ajeno.

## contracts

Formas: `Building{id, ownerUserId, name, address, city, campus}`. `Unit{id, buildingId, buildingName, campus, ownerUserId, code, type, status, areaM2, bedrooms, baseRent, version}`. `Lease{id, unitId, unitCode, buildingName, tenantUserId, ownerUserId, rentAmount, paymentDay, startDate, endDate, status, version}`. `LeaseDetail` es `Lease` más `guarantors[{fullName, documentNumber, phone, email}]`, `documents[{id, kind, fileName, createdAt}]` y `rentChanges[{ipcYear, effectiveDate, previousAmount, newAmount}]`. `Upload{uploadUrl, objectKey, expiresAt}`.

| Ruta | Entrada | Salida |
| --- | --- | --- |
| `GET /buildings` | `ownerUserId?`, `campus?` | `Page<Building>` |
| `POST /buildings` | `{ownerUserId, name, address, city, campus}` | `Building` |
| `GET /buildings/{id}` | | `Building` |
| `PUT /buildings/{id}` | igual que crear | `Building` |
| `GET /units` | `buildingId?`, `ownerUserId?`, `status?`, `type?`, `campus?` | `Page<Unit>` |
| `POST /units` | `{buildingId, code, type, areaM2, bedrooms, baseRent}` | `Unit` |
| `GET /units/{id}` | | `Unit` más `photos[{id, url, contentType}]` |
| `PUT /units/{id}` | `{code, type, areaM2, bedrooms, baseRent, version}` | `Unit` |
| `PUT /units/{id}/status` | `{status, version}`; a mano solo entre `AVAILABLE` y `UNDER_REPAIR` | `Unit` |
| `POST /units/{id}/photos/upload-url` | `{fileName, contentType}` | `Upload` |
| `POST /units/{id}/photos` | `{objectKey, contentType}` | `{id, url, contentType}` |
| `DELETE /units/{id}/photos/{photoId}` | | 204 |
| `GET /leases` | `tenantUserId?`, `ownerUserId?`, `unitId?`, `status?` | `Page<Lease>` |
| `POST /leases` | `{unitId, tenantUserId, rentAmount, paymentDay, startDate, endDate, guarantors[]}` | `LeaseDetail` en `DRAFT` |
| `GET /leases/{id}` | | `LeaseDetail` |
| `POST /leases/{id}/activation` | | `LeaseDetail`; la unidad pasa a `LEASED` y se emite `lease.created` |
| `POST /leases/{id}/termination` | `{reason}` | `LeaseDetail`; la unidad vuelve a `AVAILABLE` |
| `POST /leases/{id}/rent-increases` | `{ipcYear, effectiveDate}` | `{ipcYear, effectiveDate, previousAmount, newAmount}` |
| `POST /leases/{id}/documents/upload-url` | `{fileName, contentType}` | `Upload` |
| `POST /leases/{id}/documents` | `{kind, objectKey, fileName}` | `{id, kind, fileName, createdAt}` |
| `GET /leases/{id}/documents/{documentId}/download-url` | | `{url, expiresAt}` |
| `GET /ipc-rates` | | `[{year, percentage}]` |
| `PUT /ipc-rates/{year}` | `{percentage}` | `{year, percentage}` |

Una tarea periódica pasa a `EXPIRED` los contratos activos vencidos y libera la unidad.

## payments

Formas: `Invoice{id, leaseId, unitId, tenantUserId, ownerUserId, period, issueDate, dueDate, totalAmount, paidAmount, pendingAmount, status}`. `InvoiceDetail` es `Invoice` más `items[{concept, description, amount}]` y `payments[Payment]`. `Payment{id, invoiceId, amount, method, reference, paidAt}`. `Receipt{id, paymentId, number, status, downloadUrl?}`.

| Ruta | Entrada | Salida |
| --- | --- | --- |
| `POST /invoices/generation` | `{period}`; toma de contracts los contratos activos; repetir no duplica | 200 `{created, skipped}` |
| `GET /invoices` | `tenantUserId?`, `ownerUserId?`, `leaseId?`, `status?`, `period?`, `dueWithinDays?` (solo con saldo) | `Page<Invoice>` |
| `GET /invoices/{id}` | | `InvoiceDetail` |
| `POST /invoices/overdue-evaluation` | `{asOf?}`; marca mora, recalcula el interés y emite `invoice.overdue` una vez por cuenta | 200 `{evaluated, overdue}` |
| `POST /payments` | `Idempotency-Key`; `{invoiceId, amount, method, reference?}` | `{payment, invoice{status, pendingAmount}, receipt{id, number, status}}`; 422 si supera el saldo |
| `GET /payments` | `invoiceId?`, `tenantUserId?` | `Page<Payment>` |
| `GET /payments/{id}` | | `Payment` más `tenantUserId` y `ownerUserId` |
| `GET /balances/{tenantUserId}` | | `{tenantUserId, pendingAmount, overdueAmount, openInvoices, nextDueDate?}` |
| `GET /receipts/{paymentId}` | | `Receipt`; `downloadUrl` solo si está `READY` |
| `POST /receipts/{paymentId}/retry` | solo si está `FAILED` | 202 `Receipt` |
| `GET /late-fee-rates` | | `[{validFrom, monthlyRate}]` |
| `PUT /late-fee-rates/{validFrom}` | `{monthlyRate}` | `{validFrom, monthlyRate}` |

La fecha de vencimiento es el `paymentDay` del contrato dentro del periodo. El interés de mora se calcula por tramos: desde el vencimiento hasta la fecha de evaluación, cada tramo entre abonos usa el saldo de canon que había en él; la suma de saldo por días de cada tramo, por `monthlyRate` (fracción: 0.02 es 2 %) entre 30, se redondea al peso una sola vez. Así un abono nunca reduce el interés ya causado. Los abonos cubren primero el canon. Va en un único ítem `LATE_INTEREST` que se recalcula; la tasa es la vigente en la fecha de evaluación y sin tasa no hay interés. El número de recibo es `TECHO-<año>-<consecutivo de 6 dígitos>`. Tras `receipt.failed` se reintenta solo hasta 3 intentos.

## maintenance

Formas: `Request{id, unitId, leaseId, tenantUserId, ownerUserId, technicianUserId?, category, priority, description, status, channel, createdAt, closedAt?}`. `RequestDetail` es `Request` más `closingNotes?`, `attachments[{id, kind, contentType, url}]` (solo confirmados) y `history[{fromStatus?, toStatus, changedBy, note?, changedAt}]`.

| Ruta | Entrada | Salida |
| --- | --- | --- |
| `GET /requests` | `tenantUserId?`, `ownerUserId?`, `technicianUserId?`, `unitId?`, `status?` | `Page<Request>` |
| `POST /requests` | `{leaseId, tenantUserId, category, priority, description}`; valida en contracts que el contrato esté activo y sea del inquilino | `RequestDetail`; `channel` sale de `X-Client` (`web`, `admin` o `bot`) |
| `GET /requests/{id}` | | `RequestDetail` |
| `POST /requests/{id}/assignment` | `{technicianUserId}`; desde `OPEN` o `ASSIGNED` | `RequestDetail` |
| `POST /requests/{id}/start` | desde `ASSIGNED` | `RequestDetail` |
| `POST /requests/{id}/closure` | `{closingNotes}`; desde `IN_PROGRESS` y con al menos una evidencia confirmada | `RequestDetail` |
| `DELETE /requests/{id}` | cancela desde `OPEN` o `ASSIGNED` | 204 |
| `POST /attachments/upload-url` | `{requestId, kind, fileName, contentType}` | `{attachmentId, uploadUrl, expiresAt}` |
| `POST /attachments/{id}/confirmation` | `{requestId}` y `Remote-User` obligatorios; si el adjunto no es de esa solicitud o no lo creó ese usuario (`uploaded_by`) responde 404 sin cambiar nada; después comprueba que el objeto exista | `{id, kind, contentType, url}` |

Transición no permitida: 409. Solo se aceptan `image/jpeg`, `image/png` y `image/webp`; los documentos de contrato, solo `application/pdf`.

## portal-api

Requiere identidad. Grupos: `inquilinos`, `propietarios`, `tecnicos`. El navegador llega por `/api/*`. Devuelve las formas de los servicios.

| Ruta | Grupos | Qué hace |
| --- | --- | --- |
| `GET /session` | todos | `{userId, name, email, groups}` |
| `GET /home` | todos | `{balance?, leases[Lease], openRequests[Request], pendingInvoices[Invoice]}` según el grupo; para técnicos, sus solicitudes asignadas |
| `GET /leases`, `GET /leases/{id}` | inquilinos, propietarios | los propios (`Page<Lease>`, `LeaseDetail`) |
| `GET /invoices`, `GET /invoices/{id}` | inquilinos, propietarios | las propias; filtro `status?` |
| `POST /payments` | inquilinos | `Idempotency-Key`; `{invoiceId, amount, method}`, igual respuesta que payments |
| `GET /payments/{id}/receipt` | inquilinos, propietarios | `Receipt` |
| `GET /maintenance-requests`, `GET /maintenance-requests/{id}` | todos | las propias o asignadas |
| `POST /maintenance-requests` | inquilinos | `{leaseId, category, priority, description}` |
| `POST /maintenance-requests/{id}/start`, `.../closure` | tecnicos | las asignadas a quien llama |
| `DELETE /maintenance-requests/{id}` | inquilinos | cancela la propia |
| `POST /uploads` | inquilinos (`REPORT`), tecnicos (`EVIDENCE`) | `{requestId, kind, fileName, contentType}` |
| `POST /uploads/{attachmentId}/confirmation` | quien la creó | `{requestId}`; comprueba que la solicitud sea de quien llama (o esté asignada a quien llama) y lo reenvía a maintenance, que comprueba el adjunto |
| `POST /telegram-links` | todos | `{code, expiresAt}`, pedido al bot |
| `GET /bot/balance` | bot | saldo del `Remote-User` |
| `GET /bot/leases` | bot | `[Lease]` activos del `Remote-User` |
| `POST /bot/maintenance-requests` | bot | `{leaseId, category, description}`, prioridad `MEDIUM` |
| `POST /bot/uploads`, `POST /bot/uploads/{attachmentId}/confirmation` | bot | como `/uploads`, kind `REPORT`; la confirmación también lleva `{requestId}` |

Las rutas `/bot/*` exigen `X-Api-Key` válida y toman el usuario de `Remote-User`, que el bot pone a partir del vínculo del chat. No dependen del proveedor de identidad y nunca se publican por el gateway.

## admin-api

Solo el grupo `admins`; los demás reciben 403.

| Ruta | Qué hace |
| --- | --- |
| `GET /session` | `{userId, name, email, groups}` |
| `GET /dashboard` | `{units{total, available, leased, underRepair}, overdue{count, amount}, maintenance{open, assigned, inProgress}}` |
| `GET /users` | `group?`; `Page<{userId, name, email, groups}>` desde lldap por GraphQL |
| `/buildings`, `/units`, `/leases`, `/ipc-rates` | las mismas rutas, métodos y formas de contracts |
| `GET /late-fee-rates`, `PUT /late-fee-rates/{validFrom}` | como en payments |
| `GET /invoices`, `GET /invoices/{id}`, `POST /invoices/generation`, `POST /invoices/overdue-evaluation` | como en payments |
| `GET /maintenance-requests`, `GET /maintenance-requests/{id}`, `POST /maintenance-requests/{id}/assignment` | como en maintenance; al asignar, comprueba en lldap que el usuario exista y sea del grupo `tecnicos`, y si no responde 422 `TECHNICIAN_NOT_VALID` |

## bot

| Ruta | Auth | Qué hace |
| --- | --- | --- |
| `POST /link-codes` | `X-Api-Key` | `{userId}`; devuelve `{code, expiresAt}`: 6 caracteres sin ambiguos, vence en 10 minutos, un solo uso |
| `POST /messages` | `X-Api-Key` | `{userId, text}`; 200 `{delivered}`; falso si no hay chat vinculado |
| `POST /fake/updates` | solo en modo falso | `{chatId, text?, photoFileName?}`; devuelve `{replies[]}` |
| `GET /fake/outbox` | solo en modo falso | `{messages[{chatId, text, sentAt}]}` |

Comandos: `/start`, `/vincular <codigo>`, `/saldo`, `/solicitud` (conversación guiada, con fotos) y `/ayuda`. Al llamar a `portal-api` envía `X-Api-Key`, `X-Client: bot` y `Remote-User`. En modo falso las fotos usan una imagen de prueba generada.

## notifications

Consume la cola de notificaciones y avisa por correo y por el bot. Destinatarios: `lease.created` a inquilino y propietario; `invoice.issued`, `invoice.overdue`, `rent.reminder-due` y `receipt.ready` al inquilino; `payment.registered` a inquilino y propietario; `maintenance.created` al propietario; `maintenance.assigned` a técnico e inquilino; `maintenance.closed` a inquilino y propietario. El correo y el nombre salen de lldap. Todo correo termina con el aviso académico.
