---
diataxis: reference
verificado: 2026-12-01
---

# TECHO-1: Validación de mora en pagos

Como administrador, quiero que la suite de pruebas de [[techo-payments]] detecte errores en el cálculo de intereses de mora antes de integrar cambios.

## Criterios de aceptación

- Al ejecutar las pruebas de `techo-payments`, cualquier desviación en el cálculo por tramos falla la construcción.
- La respuesta de `POST /invoices/overdue-evaluation` mantiene el formato definido en [[Contratos-Transversales]].
