---
diataxis: reference
verificado: 2026-12-01
---

# TECHO-4: Paridad de variables entre ambientes en Terraform

Como administrador, quiero que las variables usadas por la plantilla de ECS en [[techo-infra]] estén completas en `dev`, `staging` y `prod`.

## Criterios de aceptación

- Cada variable requerida por `modules/servicio-ecs/task-definition.json.tftpl` existe en `environments/dev.tfvars`, `staging.tfvars` y `prod.tfvars`.
- `terraform fmt -check`, `init -backend=false` y `validate` pasan sin errores.
