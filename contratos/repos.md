# Repos y carpetas

La raíz del workspace es el repo `techo`. Los demás van como submódulos con URL relativa `../<repo>.git`.

| Repo | Ruta | Categoría | Servicio de Compose | Perfil |
| --- | --- | --- | --- | --- |
| techo | `.` | | | |
| techo-web | `apps/techo-web` | frontend | `web` | `apps` |
| techo-admin | `apps/techo-admin` | frontend | `admin` | `apps` |
| techo-portal-api | `services/techo-portal-api` | api | `portal-api` | `apis` |
| techo-admin-api | `services/techo-admin-api` | api | `admin-api` | `apis` |
| techo-contracts | `services/techo-contracts` | servicio | `contracts` | `services` |
| techo-payments | `services/techo-payments` | servicio | `payments` | `services` |
| techo-maintenance | `services/techo-maintenance` | servicio | `maintenance` | `services` |
| techo-bot | `integrations/techo-bot` | integracion | `bot` | `integrations` |
| techo-notifications | `integrations/techo-notifications` | integracion | `notifications` | `integrations` |
| techo-reminders | `functions/techo-reminders` | lambda | `reminders` | `integrations` |
| techo-receipts | `functions/techo-receipts` | lambda | `receipts` | `integrations` |
| techo-db | `data/techo-db` | database | `migrations` | `services` |
| techo-infra | `infra/techo-infra` | iac | | |
| techo-monitoring | `infra/techo-monitoring` | iac | | |
| techo-java-commons | `libs/techo-java-commons` | library | | |
| techo-dev | `tools/techo-dev` | tools | infraestructura | `tools` |
| techo-ci | `ci/techo-ci` | pipeline | | |

La carpeta de la marca es el submódulo `.ud-manual-marca/`, de `https://github.com/Juferoga/ud-manual-marca.git`.

## Flujo: trunk en todos los repos

- Solo existe la rama permanente `main`, protegida.
- Ramas cortas `feature/<desc>-TECHO-<n>` y `hotfix/<desc>-TECHO-<n>` (`<n>` es el número de la historia), con PR a `main`.
- No hay ramas por ambiente. La imagen que se construye en `main` se identifica por su commit y se promueve sin reconstruir.
- Ambientes `dev`, `staging` y `prod`. Los tags marcan la promoción: `dev-vX.Y.Z`, `staging-vX.Y.Z` y `vX.Y.Z` (prod). Infra y librerías se versionan igual. La CI de un tag solo verifica: lo que se despliega es la imagen construida desde `main`.
- Los sprints de Jira duran 14 días desde el 2026-11-30 y no aparecen en los nombres de rama.

## Terraform

Estructura estándar de módulos: en la raíz `main.tf`, `variables.tf`, `outputs.tf` y `versions.tf`; módulos propios en `modules/<nombre>/` con sus tres archivos; un `environments/<ambiente>.tfvars` para `dev`, `staging` y `prod`.

La task definition de ECS es una sola plantilla, `modules/servicio-ecs/task-definition.json.tftpl` en `techo-infra`, que se completa con variables por servicio y por ambiente. Los repos de aplicación no guardan task definitions.

El OpenAPI de las APIs de entrada vive en `infra/techo-infra/openapi/`, como `portal-api.openapi.json` y `admin-api.openapi.json`. No se crea un API Gateway en AWS.
