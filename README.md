# Techo

Techo es una plataforma para administrar arriendos de estudiantes de la Universidad Distrital, hecha para la materia de Arquitectura de Software y Patrones de Diseño.

> Proyecto académico, no es un canal oficial de la Universidad Distrital.

Este es el repo raíz: [brain](brain/Indice.md), [arquitectura](arquitectura/README.md), [patrones](PATRONES.md) y [contratos](contratos/reglas.md).

La interfaz usa la marca U. Distrital digital según el `design.md` del [manual de marca](https://github.com/Juferoga/ud-manual-marca), montado en `.ud-manual-marca/`.

## Estado

| Parte | Estado |
| --- | --- |
| Datos y librería común: `techo-db`, `techo-java-commons` | construidos |
| Servicios: `techo-contracts`, `techo-payments`, `techo-maintenance` | construidos |
| APIs: `techo-portal-api`, `techo-admin-api` | construidas |
| Fronts: `techo-web`, `techo-admin` | construidos |
| Integraciones: `techo-bot`, `techo-notifications` | construidas; el bot en local usa el modo falso |
| Herramientas: `techo-dev`, `techo-ci` | construidas |
| Funciones: `techo-reminders`, `techo-receipts` | construidas; corren en el Compose de `techo-dev` y `smoke` comprueba que el recibo llega a `READY` y que el recordatorio llega por correo |
| Infraestructura: `techo-infra`, `techo-monitoring` | construidas; validadas con `terraform fmt`, `init -backend=false` y `validate`, sin aplicar en AWS |
| Datos de demostración e historias | generador con Faker `es_CO` y comando `techo-stack demo load` en `techo-dev`, que alimenta los tableros de negocio de Grafana, e historias `TECHO-1` a `TECHO-6` en `brain/historias/` |
| Submódulos de los repos | faltan; solo está registrado el de la marca |

Las funciones `techo-receipts` y `techo-reminders` se levantan con el perfil `integrations` de `techo-dev`: el recibo de cada pago pasa de `REQUESTED` a `READY` y `reminders` publica recordatorios cuando se le invoca, porque en local nada lo programa. Los tableros de Grafana (salud, ocupación, mora y mantenimiento) también salen de `techo-dev`.

Lo construido se ha probado solo en local, con las pruebas de cada repo, casi siempre con dobles, y con `smoke` de `techo-dev`. No se ha probado:

- AWS: no se ha creado ni aplicado nada; `alb-oidc` y la publicación por SNS solo se probaron con dobles;
- GitHub: ningún workflow se ha ejecutado allí;
- un navegador real: `smoke` entra por HTTP y los fronts se prueban con jsdom;
- Telegram y Amazon SES de verdad.

Cada [ADR](arquitectura/adr/README.md) y cada nota del [brain](brain/Indice.md) dice sus límites.

## Repos

Los repos de Techo son privados, así que necesitas acceso a ellos. El manual de marca es la excepción.

Todos usan trunk: solo `main` es permanente y las ramas cortas son `feature/<desc>-TECHO-<n>` y `hotfix/<desc>-TECHO-<n>`. Los ambientes son `dev`, `staging` y `prod`, y la misma imagen se promueve con los tags `dev-vX.Y.Z`, `staging-vX.Y.Z` y `vX.Y.Z` ([ADR 0009](arquitectura/adr/0009-flujo-trunk-y-promocion-de-la-misma-imagen.md)).

| Repo | Ruta | Categoría | Qué es |
| --- | --- | --- | --- |
| [techo](https://github.com/Juferoga/techo) | `.` | | repo raíz |
| [techo-web](https://github.com/Juferoga/techo-web) | `apps/techo-web` | frontend | portal en React |
| [techo-admin](https://github.com/Juferoga/techo-admin) | `apps/techo-admin` | frontend | consola en Angular |
| [techo-portal-api](https://github.com/Juferoga/techo-portal-api) | `services/techo-portal-api` | api | API del portal, Spring Boot |
| [techo-admin-api](https://github.com/Juferoga/techo-admin-api) | `services/techo-admin-api` | api | API de la consola, Quarkus |
| [techo-contracts](https://github.com/Juferoga/techo-contracts) | `services/techo-contracts` | servicio | propiedades y contratos, Quarkus |
| [techo-payments](https://github.com/Juferoga/techo-payments) | `services/techo-payments` | servicio | cobros y pagos, NestJS |
| [techo-maintenance](https://github.com/Juferoga/techo-maintenance) | `services/techo-maintenance` | servicio | mantenimiento, Spring Boot |
| [techo-bot](https://github.com/Juferoga/techo-bot) | `integrations/techo-bot` | integracion | bot de Telegram, Python |
| [techo-notifications](https://github.com/Juferoga/techo-notifications) | `integrations/techo-notifications` | integracion | correo y Telegram, Express |
| [techo-reminders](https://github.com/Juferoga/techo-reminders) | `functions/techo-reminders` | lambda | recordatorios, Python |
| [techo-receipts](https://github.com/Juferoga/techo-receipts) | `functions/techo-receipts` | lambda | recibos en PDF, Node |
| [techo-db](https://github.com/Juferoga/techo-db) | `data/techo-db` | database | migraciones de Postgres |
| [techo-infra](https://github.com/Juferoga/techo-infra) | `infra/techo-infra` | iac | infraestructura en Terraform y OpenAPI de las APIs |
| [techo-monitoring](https://github.com/Juferoga/techo-monitoring) | `infra/techo-monitoring` | iac | observabilidad en Terraform |
| [techo-java-commons](https://github.com/Juferoga/techo-java-commons) | `libs/techo-java-commons` | library | librería común de Java |
| [techo-dev](https://github.com/Juferoga/techo-dev) | `tools/techo-dev` | tools | entorno local con Compose |
| [techo-ci](https://github.com/Juferoga/techo-ci) | `ci/techo-ci` | pipeline | workflows reutilizables |

## Cómo se corre

La raíz no levanta servicios: lo hace `techo-dev`, que construye las imágenes desde las carpetas de los demás repos. El código y Docker van en la misma máquina ([ADR 0008](arquitectura/adr/0008-computo-en-una-sola-maquina.md)). Necesitas Git, Docker con Compose 5, `python3` 3.9 o superior, `openssl` y memoria suficiente: unos 2 GiB para el stack levantado, según una sola medición, y más para construir.

```bash
git clone --recurse-submodules https://github.com/Juferoga/techo.git
cd techo
```

Como los repos todavía no son submódulos, ese clon solo trae la marca. Antes de seguir, cada repo construido debe estar en la ruta de la tabla.

```bash
tools/techo-dev/bin/techo-stack init
tools/techo-dev/bin/techo-stack up --profile apps --profile apis --profile services --profile integrations --profile tools
tools/techo-dev/bin/techo-stack demo load
tools/techo-dev/bin/techo-stack smoke
```

`init` genera el `.env` y los secretos locales, `up` construye de a una imagen, aplica las migraciones y levanta todo, `demo load` carga datos falsos para los tableros de negocio de Grafana, y `smoke` recorre el sistema de punta a punta. Para apagar, `tools/techo-dev/bin/techo-stack down`; con `-v` además borra los datos. El portal queda en `https://portal.techo.localhost:8443` y la consola en `https://admin.techo.localhost:8443`. Los usuarios de juguete, el certificado local y los demás comandos están en el README de `techo-dev`.

Los puertos quedan en el `127.0.0.1` de esa máquina. Si usas el navegador desde otra, abre un túnel SSH que conserve los números. Para el portal basta con la entrada; registrar el segundo factor de la consola pide además Mailpit, en el 8025:

```bash
ssh -L 8443:127.0.0.1:8443 -L 8025:127.0.0.1:8025 <usuario>@<equipo>
```

Un contexto de Docker remoto es opcional: en ese caso define `TECHO_DOCKER_CONTEXT=<tu-contexto>` y `TECHO_SSH_HOST=<usuario>@<equipo>` en el `.env` de `techo-dev`. Si Docker es local, déjalas vacías.

## Cómo se prueba

La raíz:

```bash
python3 -B -m unittest discover -s tests -t .
docker build --target test .
```

La primera forma comprueba además que existan las rutas y las clases que citan los documentos, en los repos que estén en su carpeta. Lo que no esté se omite, como pasa en el contenedor y en el CI.

Los demás repos, cada uno desde su carpeta:

| Repos | Comando |
| --- | --- |
| `techo-contracts`, `techo-maintenance`, `techo-portal-api`, `techo-admin-api` | `docker build --build-context commons=../../libs/techo-java-commons --target test .` |
| `techo-web`, `techo-admin` | `docker build --build-context brand=../../.ud-manual-marca --target test .` |
| `techo-java-commons`, `techo-payments`, `techo-bot`, `techo-notifications`, `techo-db`, `techo-dev`, `techo-ci` | `docker build --target test .` |

`techo-db` tiene además una integración con un Postgres desechable: `python3 -B -m tests.integration`. De punta a punta, `smoke` con el stack levantado.

## Licencia

El código y el contenido propio de este repositorio (documentación, contratos y pruebas) se publican bajo la
[GNU General Public License, versión 2](LICENSE) (GPL-2.0-only).

No cubre, porque no es nuestro:

- **Material de la Universidad Distrital**: el escudo y la marca U. Distrital, incluido el kit calcado, que llegan por el submódulo `.ud-manual-marca/`. Su uso se rige por las normas de la Universidad.
- **Fuentes** Montserrat y Lato: siguen con la SIL Open Font License. Toda imagen que las copie copia también sus archivos `OFL-*.txt`.

El submódulo declara su propia licencia y sus exclusiones en su README.
