---
diataxis: reference
verificado: 2026-12-01
---

# Contratos transversales

La carpeta `contratos/` es la fuente de verdad de lo que comparten dos o más repos.

| Tema | Archivo |
| --- | --- |
| Reglas de contenido, Git, licencia, archivos ignorados, código, cómputo y referencias | [reglas.md](../../contratos/reglas.md) |
| Repos, rutas, categorías, flujo trunk, ambientes, Terraform y task definition | [repos.md](../../contratos/repos.md) |
| Puertos y direcciones del navegador | [puertos.md](../../contratos/puertos.md) |
| Convenciones HTTP, cabeceras, errores RFC 9457 y observabilidad común | [api.md](../../contratos/api.md) |
| Rutas, formas y quién autoriza en cada API y servicio | [http.md](../../contratos/http.md) |
| Esquemas, usuarios, migraciones, tablas y estados | [datos.md](../../contratos/datos.md) |
| Columnas y restricciones | [modelo.md](../../contratos/modelo.md) |
| Identidad, clientes OIDC y adaptador de identidad | [identidad.md](../../contratos/identidad.md) |
| Eventos, colas, saga, correo y archivos | [mensajeria.md](../../contratos/mensajeria.md) |
| Datos de cada evento | [esquemas.md](../../contratos/eventos/esquemas.md) |
| Tabla de rutas de eventos | [rutas.json](../../contratos/eventos/rutas.json) |
| Librería Java común | [java-commons.md](../../contratos/java-commons.md) |
| Variables de entorno | [variables.md](../../contratos/variables.md) |
| Versiones de imágenes y librerías | [versiones.md](../../contratos/versiones.md) |
| Integración continua | [ci.md](../../contratos/ci.md) |

## Cómo se cambia un contrato

Los contratos los edita quien mantiene el repo raíz. Si encuentras un error o un hueco, repórtalo en lugar de desviarte en silencio.
