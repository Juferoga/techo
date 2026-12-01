---
diataxis: reference
verificado: 2026-12-01
---

# TECHO-5: Reversibilidad de migraciones en techo-db

Como administrador, quiero que toda migración SQL en [[techo-db]] tenga su script de reversa en `db/rollback/` para recuperar el esquema en caso de fallo.

## Criterios de aceptación

- Por cada archivo en `db/migration/<esquema>/` existe su par en `db/rollback/<esquema>/`.
- Las pruebas de migraciones de `techo-db` validan la paridad antes de integrar.
