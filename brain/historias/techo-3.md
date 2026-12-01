---
diataxis: reference
verificado: 2026-12-01
---

# TECHO-3: Consistencia entre portal-api y OpenAPI de entrada

Como propietario, quiero que todas las rutas expuestas por [[techo-portal-api]] estén declaradas en el contrato OpenAPI de [[techo-infra]].

## Criterios de aceptación

- Toda ruta nueva en `techo-portal-api` se declara en `openapi/openapi.yaml` y en `infra/techo-infra/openapi/portal-api.openapi.json`.
- Las rutas no declaradas se detectan antes de integrar a `main`.
