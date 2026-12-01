---
diataxis: reference
verificado: 2026-12-01
---

# TECHO-6: Aviso de ventana de mantenimiento transversal

Como inquilino, quiero ver en [[techo-web]] un aviso de mantenimiento servido desde [[techo-portal-api]] y configurable desde [[techo-infra]].

## Criterios de aceptación

- `techo-web` muestra el aviso cuando la configuración del portal lo activa.
- `techo-portal-api` expone el indicador en la sesión del portal y `techo-infra` declara la variable de entorno en la plantilla de ECS.
