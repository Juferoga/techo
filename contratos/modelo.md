# Modelo físico

Convenciones: llaves `uuid` generadas por la aplicación; fechas y horas en `timestamptz`; dinero en `bigint`; estados y tipos en `text` con restricción `check`; usuarios como `text` (el `uid`); nombres en `snake_case`. Toda llave foránea es del mismo esquema y lleva índice. Las columnas son `not null` salvo las marcadas con `?`. Las tablas con `version` usan bloqueo optimista. Donde hay `created_at` y `updated_at`, ambas son `timestamptz`.

## Comunes

- `outbox_events` (en contracts, payments y maintenance): `event_id uuid pk`, `event_type text`, `version int`, `occurred_at`, `request_id text`, `traceparent text`, `payload jsonb` (el `data` del evento), `published_at ?`, `attempts int` por defecto 0, `last_error text ?`. Índice parcial por `occurred_at` donde `published_at` es nulo. `source` es el nombre del servicio y no se guarda.
- `processed_events` (en payments y notifications): `event_id uuid pk`, `processed_at`. notifications guarda además un UUID versión 5 por cada entrega hecha (evento, usuario y canal) para no repetirla en un reintento, así que sus filas no equivalen a eventos.

## contracts

| Tabla | Columnas | Reglas |
| --- | --- | --- |
| `buildings` | `id`, `owner_user_id`, `name`, `address`, `city`, `campus`, `created_at`, `updated_at` | `campus` en `INGENIERIA`, `MACARENA`, `TECNOLOGICA`, `VIVERO`, `ASAB`, `BOSA` |
| `units` | `id`, `building_id`, `code`, `type`, `status`, `area_m2 numeric(6,2)`, `bedrooms int`, `base_rent`, `version bigint`, `created_at`, `updated_at` | `type` en `ROOM`, `STUDIO`, `APARTMENT`; `status` en `AVAILABLE`, `LEASED`, `UNDER_REPAIR`; única (`building_id`, `code`) |
| `unit_photos` | `id`, `unit_id`, `object_key`, `content_type`, `created_at` | `object_key` única |
| `leases` | `id`, `unit_id`, `tenant_user_id`, `rent_amount`, `payment_day int`, `start_date date`, `end_date date`, `status`, `terminated_at ?`, `termination_reason text ?`, `version bigint`, `created_at`, `updated_at` | `status` en `DRAFT`, `ACTIVE`, `TERMINATED`, `EXPIRED`; `payment_day` de 1 a 28; `end_date` posterior a `start_date`; un solo contrato `ACTIVE` por unidad |
| `guarantors` | `id`, `lease_id`, `full_name`, `document_number`, `phone`, `email` | |
| `lease_documents` | `id`, `lease_id`, `kind`, `object_key`, `file_name`, `created_at` | `kind` en `CONTRACT`, `IDENTIFICATION`, `OTHER`; `object_key` única |
| `ipc_rates` | `year int pk`, `percentage numeric(5,2)` | |
| `rent_changes` | `id`, `lease_id`, `ipc_year int`, `effective_date date`, `previous_amount`, `new_amount`, `created_at` | `ipc_year` referencia `ipc_rates`; única (`lease_id`, `effective_date`) |

## payments

| Tabla | Columnas | Reglas |
| --- | --- | --- |
| `invoices` | `id`, `lease_id`, `unit_id`, `tenant_user_id`, `owner_user_id`, `period char(7)`, `issue_date date`, `due_date date`, `total_amount`, `paid_amount` por defecto 0, `status`, `version bigint`, `created_at`, `updated_at` | `period` con forma `AAAA-MM`; única (`lease_id`, `period`); `status` en `PENDING`, `PARTIAL`, `PAID`, `OVERDUE`; `paid_amount` entre 0 y `total_amount` |
| `invoice_items` | `id`, `invoice_id`, `concept`, `description`, `amount` | `concept` en `RENT`, `LATE_INTEREST`, `OTHER` |
| `payments` | `id`, `invoice_id`, `amount`, `method`, `reference`, `idempotency_key`, `request_hash`, `response_body jsonb`, `paid_at`, `created_at` | `amount` positivo; `method` en `SIMULATED_TRANSFER`, `SIMULATED_CARD`, `SIMULATED_CASH`; `idempotency_key` única |
| `receipts` | `id`, `payment_id`, `number`, `object_key`, `status`, `attempts int` por defecto 0, `last_error text ?`, `created_at`, `updated_at` | `payment_id` y `number` únicas; `status` en `REQUESTED`, `READY`, `FAILED` |
| `late_fee_rates` | `valid_from date pk`, `monthly_rate numeric(6,4)` | no negativa |

## maintenance

| Tabla | Columnas | Reglas |
| --- | --- | --- |
| `requests` | `id`, `unit_id`, `lease_id`, `tenant_user_id`, `owner_user_id`, `technician_user_id ?`, `category`, `priority`, `description`, `status`, `channel`, `closing_notes text ?`, `closed_at ?`, `version bigint`, `created_at`, `updated_at` | `category` en `PLUMBING`, `ELECTRICAL`, `APPLIANCE`, `STRUCTURE`, `OTHER`; `priority` en `LOW`, `MEDIUM`, `HIGH`; `status` en `OPEN`, `ASSIGNED`, `IN_PROGRESS`, `CLOSED`, `CANCELLED`; `channel` en `web`, `admin`, `bot` |
| `attachments` | `id`, `request_id`, `kind`, `status`, `object_key`, `content_type`, `uploaded_by`, `created_at` | `kind` en `REPORT`, `EVIDENCE`; `status` en `PENDING`, `CONFIRMED`; `object_key` única |
| `status_history` | `id`, `request_id`, `from_status text ?`, `to_status`, `changed_by`, `note text ?`, `changed_at` | |

## bot

| Tabla | Columnas | Reglas |
| --- | --- | --- |
| `chat_links` | `user_id pk`, `chat_id bigint`, `linked_at` | `chat_id` única |
| `link_codes` | `code pk`, `user_id`, `expires_at`, `used_at ?` | |
