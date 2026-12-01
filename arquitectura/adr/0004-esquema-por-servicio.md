# ADR 0004: un esquema de Postgres por servicio en una instancia compartida

Estado: aceptada el 2026-12-01, con reservas.

Verificación: probado solo en local: `smoke` de `techo-dev` y la integración de `techo-db`, que se corre a mano, comprueban los permisos por usuario contra un Postgres en contenedor. Sin probar: RDS.

## Contexto

Cada servicio debe ser dueño de sus datos, pero tener un motor por servicio cuesta memoria en local y dinero en la nube.

Compartir la instancia es una decisión propia con reservas. microservices.io admite un esquema por servicio como forma de Database per Service y pide barreras que lo hagan cumplir. AWS Well-Architected, en cambio, cuenta entre sus antipatrones que los componentes compartan una base u otro almacenamiento, porque reintroduce acoplamiento e impide escalar por separado.

## Decisión

Hay una base `techo` en Postgres 17, con un esquema y un usuario para cada servicio que guarda datos.

| Esquema | Usuario |
| --- | --- |
| `contracts` | `contracts_app` |
| `payments` | `payments_app` |
| `maintenance` | `maintenance_app` |
| `bot` | `bot_app` |
| `notifications` | `notifications_app` |

La barrera es un usuario por servicio sin acceso cruzado: cada uno lee y escribe solo en su esquema. No hay llaves foráneas entre esquemas. `techo_owner` es dueño de los esquemas y ejecuta las migraciones, que viven en `techo-db` y corren aparte, como el servicio `migrations`. Los servicios no crean ni migran tablas. `grafana_reader` solo lee.

Las migraciones usan la estructura normal de Flyway:

- `db/migrations/<esquema>/` guarda archivos `V<AAAA>.<MM>.<DD>.<NN>__<descripcion>.sql`, y cada esquema tiene su propia tabla de historial.
- `db/rollback/<esquema>/` tiene un archivo por migración, con el mismo nombre y el sufijo `_rollback`.
- Flyway Community no ejecuta las reversas: las corre un script del repo, de la más nueva a la más vieja.
- Una prueba exige el par de cada migración y otra comprueba contra un Postgres desechable que aplicar, revertir y volver a aplicar funciona.

## Alternativas

| Alternativa | A favor | Por qué no |
| --- | --- | --- |
| Una instancia por servicio | aislamiento real de fallos y recursos; es lo más cercano a lo que piden las fuentes de AWS | multiplica memoria, costo y respaldos |
| Una base por servicio en la misma instancia | separación más estricta | más conexiones y administración, con la misma instancia compartida |
| Un esquema compartido | consultas y llaves foráneas fáciles | cualquier cambio de tabla afecta a todos |
| Migrar al arrancar cada servicio | el código y sus tablas se entregan juntos | cada servicio necesitaría permisos para cambiar tablas y el proyecto quiere un repo de base de datos propio |

## Consecuencias

A favor:

- Los permisos impiden que un servicio dependa por descuido de las tablas de otro.
- Hay un solo motor que levantar y respaldar.

Costos:

- La instancia es un punto de falla común: si cae, caen los cinco servicios que guardan datos. No hay la ventaja de resiliencia que AWS atribuye a un almacén por servicio.
- Memoria, disco, procesador y conexiones se comparten: un servicio puede agotar los de los demás y no se escala uno sin los otros.
- Actualizar el motor, y respaldar o restaurar la instancia entera, afecta a todos a la vez.
- La barrera depende de la configuración. No protege si un servicio se conecta como dueño del esquema o como superusuario; por eso `techo_owner` se reserva para migrar.
- `grafana_reader` cruza la barrera para leer los tableros, así que renombrar columnas puede romperlos.
- La integridad entre dominios no la garantiza la base: pueden quedar referencias huérfanas.
- No se hacen consultas que crucen esquemas desde los servicios: los datos se componen por REST o se copian por eventos.
- Las reversas quedan por fuera de Flyway: el script es nuestro y tiene que dejar el historial coherente para que la migración se pueda volver a aplicar. Revertir un esquema no devuelve los datos que una migración haya borrado.
- `techo-db` acopla las entregas: un cambio de tabla toca dos repos y las migraciones tienen que correr antes que el código que las necesita. Flyway sugiere migrar preferiblemente al arrancar la aplicación para evitar ese desajuste; al separarlo, el orden queda a nuestro cargo.

Criterio para separar: si un servicio necesita capacidad, disponibilidad o versión de motor propias, su esquema pasa a otra instancia. La ausencia de llaves foráneas entre esquemas acota ese cambio.

Los usuarios, los esquemas y sus permisos los crea el arranque de Postgres de `techo-dev`. Que ningún usuario lea esquemas ajenos se comprueba allí con `smoke` y en la prueba de integración de `techo-db`, que no corre en el CI. La raíz no ejecuta ninguna de las dos.

## Referencias

- [DP-ESQUEMA](../referencias.md#25-decisiones-propias-del-proyecto). Decisión propia del proyecto: una instancia compartida con esquema, usuario y permisos por servicio.
- [MS-DBPS](https://microservices.io/patterns/data/database-per-service.html). Admite un esquema por servicio y sugiere usuarios y permisos distintos como barrera. Matiz: sin barrera, el encapsulamiento se salta; con datos separados, las transacciones y consultas entre servicios se complican.
- [AWS-WA-ACOPLAMIENTO](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp02.html). Desaconseja nuestra decisión: lista como antipatrón compartir base de datos entre componentes.
- [AWS-DBPS](https://docs.aws.amazon.com/prescriptive-guidance/latest/modernization-data-persistence/database-per-service.html). Pide un almacén por microservicio y le atribuye que una sola base no sea punto único de fallo. Compartir instancia renuncia a eso.
- [AWS-BD-COMPARTIDA](https://docs.aws.amazon.com/prescriptive-guidance/latest/modernization-data-persistence/shared-database.html). Pide evaluar con cuidado antes de compartir base y describe el acoplamiento de desarrollo y de ejecución. No evalúa en concreto esquemas separados con permisos.
- [PG-ESQUEMAS](https://www.postgresql.org/docs/current/ddl-schemas.html). Un usuario solo accede a objetos de un esquema si tiene privilegios sobre él. La advertencia sobre superusuarios es propia.
- Decisión propia del proyecto: separar las reversas en su carpeta, su nombre, el script que las corre y las dos pruebas.
- [FLYWAY-HISTORIAL](https://documentation.red-gate.com/fd/flyway-schema-history-table-273973417.html) y [FLYWAY-MULTIESQUEMA](https://documentation.red-gate.com/flyway/flyway-blog/older-posts/january-2021-handling-multiple-schemas-in-the-same-database-with-flyway). La tabla de historial y que cada esquema tenga la suya. Matiz: la segunda es una entrada de blog archivada.
- [FLYWAY-UNDO](https://documentation.red-gate.com/flyway/reference/commands/undo). El comando de reversa de Flyway figura como función de Flyway Teams.
- [FLYWAY-MIGRACIONES](https://documentation.red-gate.com/flyway/flyway-concepts/migrations). Migraciones versionadas y aplicadas en el mismo orden en cada ambiente. Matiz: sugiere ejecutar `migrate` preferiblemente al arrancar la aplicación.
