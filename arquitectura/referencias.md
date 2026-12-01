# Referencias verificadas

Bibliografía pública para el proyecto de Arquitectura de Software y Patrones de Diseño (plataforma de arriendos con microservicios).

## Cómo leer este documento

- Fecha de verificación: 2026-12-01.
- Método: cada enlace de las entradas se abrió en esa fecha con curl y respondió con código 200 (algunos después de una redirección). La frase "Respalda" es una paráfrasis propia de lo leído en el texto extraído de la página o del fragmento pertinente de ella. No hay citas textuales de las fuentes, salvo nombres de campos, cabeceras y parámetros.
- Que un enlace esté verificado no significa que se haya leído el libro o la obra completa que describe. Revisa la sección "Obras mencionadas sin verificar".
- "Matiz" marca lo que la fuente limita, desaconseja o contradice. "Aplicación" es una inferencia propia para el proyecto, no algo que diga la fuente.
- Cita cada fuente por su identificador, por ejemplo [MS-SAGA], desde los ADR y desde PATRONES.md.
- Formato de los identificadores: mayúsculas sin tildes, dígitos y guiones, con al menos un guion, empezando por la familia de la fuente. Son estables: no se renombran ni se reutilizan.
- Cada fuente es una viñeta de la forma `- **[ID]** "Título". Autor. <url>` y quien la cita enlaza esa misma URL, con su ancla si la tiene.
- Las decisiones propias empiezan por `DP-`. No tienen URL propia: son filas de la tabla de la sección 25 y se citan enlazando esa sección de este archivo, con el ancla `#25-decisiones-propias-del-proyecto`.
- La documentación en línea cambia. Vuelve a comprobar los enlaces y las versiones antes de la entrega.

## Matices que el equipo debe leer primero

1. Un esquema por servicio es la forma débil de la separación de datos. microservices.io lo acepta como variante de Database per Service si hay una barrera real (usuarios y permisos distintos), pero AWS Well-Architected incluye compartir base de datos entre componentes como antipatrón. Ver [MS-DBPS], [AWS-WA-ACOPLAMIENTO] y [AWS-BD-COMPARTIDA].
2. Fowler recomienda empezar con un monolito y Thoughtworks advirtió contra la adopción de microservicios por moda. El ADR debe responder a estas objeciones. Ver [MS-MONOLITO-PRIMERO], [MS-PRIMA] y [MS-ENVIDIA].
3. `forward_auth` de Caddy tuvo dos fallos de suplantación de cabeceras de identidad. El primero se corrigió en 2.11.2 y el segundo en 2.11.4. Un tercer aviso, sobre conexiones enviadas al destino equivocado al combinarlo con `reverse_proxy`, se corrigió en 2.11.5. Ver [CADDY-CVE-COPIA], [CADDY-CVE-FASTCGI] y [CADDY-AVISO-CONEXION].
4. El ALB con `authenticate-oidc` exige que el DNS del proveedor de identidad se pueda resolver públicamente y que sus certificados vengan de una autoridad pública de confianza. Solo `x-amzn-oidc-data` va firmada. Ver [AWS-ALB-AUTH].
5. Authelia ofrece su rol de proveedor OpenID Connect como beta abierta, aunque declara estar certificado. Ver [AUTHELIA-OIDC].
6. `Idempotency-Key` sigue siendo un borrador de Internet, no una RFC. El propio texto pide citarlo solo como trabajo en curso. Ver [IETF-IDEMPOTENCIA].
7. RFC 6648 y RFC 9110 desaconsejan el prefijo `X-` en nombres nuevos. `X-Request-Id` es una convención de hecho. Ver [IETF-RFC6648] y [HTTP-NOMBRES].
8. Las colas estándar de SQS entregan al menos una vez y pueden desordenar. El orden que busca el Transactional Outbox no se conserva solo con publicar en orden si el consumo pasa por una cola estándar. Ver [SQS-ESTANDAR] y [MS-OUTBOX].
9. Con raw message delivery hacia SQS, SNS descarta los mensajes que llevan más de 10 atributos. Ver [SNS-RAW].
10. Promtail está fuera de soporte desde el 2 de marzo de 2026. Usa Alloy. Ver [LOKI-PROMTAIL].
11. En GitHub, la disponibilidad de ambientes, revisores obligatorios y rulesets en repositorios privados depende del plan. Ver [GH-AMBIENTES-GESTION], [GH-AMBIENTES-REGLAS] y [GH-RULESETS].
12. Las páginas antiguas de buenas prácticas del pilar de fiabilidad de AWS se declaran de referencia histórica. Aquí se usan las URL nuevas dentro de `/framework/`.
13. En Authelia el claim `sub` es un UUID opaco, no el nombre de usuario, y su documentación reserva `preferred_username` para crear cuentas, no para identificarlas. Afecta a `alb-oidc`, porque el identificador del sistema es el `uid` de lldap. El proyecto toma el `uid` de `preferred_username` contra ese consejo. Ver [AUTHELIA-CLAIMS] y [DP-UID].
14. RFC 9110 define `PUT` como crear o reemplazar el estado del recurso. Para cambios parciales menciona otros caminos, como `PATCH`. Ver [IETF-RFC9110].

## 1. Microservicios: a favor y en contra

- **[MS-PATRON]** "Microservice Architecture pattern". Chris Richardson, microservices.io. <https://microservices.io/patterns/microservices.html>
  - Respalda: estructurar la aplicación como dos o más servicios desplegables de forma independiente y débilmente acoplados, y evaluarlo con fuerzas opuestas: a favor de separar (autonomía de equipos, pipeline rápido, tecnologías distintas) y a favor de agrupar (interacciones simples, preferencia por ACID, menor acoplamiento).

- **[MS-ARTICULO]** "Microservices". James Lewis y Martin Fowler. <https://martinfowler.com/articles/microservices.html>
  - Respalda: la descripción del estilo y sus características, entre ellas la gestión descentralizada de datos (cada servicio gestiona su base de datos) y "smart endpoints and dumb pipes".

- **[MS-MONOLITO-PRIMERO]** "Monolith First". Martin Fowler, 2015. <https://martinfowler.com/bliki/MonolithFirst.html>
  - Respalda en contra: según su observación, los casos de éxito suelen partir de un monolito que creció y se dividió, mientras que construir microservicios desde cero suele acabar en problemas. Sus razones son YAGNI y la dificultad de fijar límites estables al inicio.
  - Matiz: el autor reconoce que la postura no es unánime y que tiene poca evidencia de que diseñar un monolito modular garantice una división posterior. También menciona empezar con pocos servicios de grano grueso como otra vía.

- **[MS-PRIMA]** "Microservice Premium". Martin Fowler, 2015. <https://martinfowler.com/bliki/MicroservicePremium.html>
  - Respalda en contra: los microservicios añaden complejidad y coste propios (despliegue automatizado, monitoreo, manejo de fallos, consistencia eventual). Recomienda no considerarlos salvo que el sistema sea demasiado complejo para manejarlo como monolito.

- **[MS-COMPROMISOS]** "Microservice Trade-Offs". Martin Fowler, 2015. <https://martinfowler.com/articles/microservice-trade-offs.html>
  - Respalda: los beneficios (límites de módulo fuertes, despliegue independiente, diversidad tecnológica) frente a los costes (distribución, consistencia eventual, complejidad operativa).

- **[MS-CONTRA-MONOLITO]** "Don't start with a monolith". Stefan Tilkov, publicado en martinfowler.com, 2015. <https://martinfowler.com/articles/dont-start-monolith.html>
  - Respalda: el contraargumento. Cuando la meta es una arquitectura de microservicios, el autor sostiene que empezar con un monolito suele ser un error y que conviene pensar en la división desde el inicio.

- **[MS-ENVIDIA]** "Microservice envy". Thoughtworks Technology Radar. <https://www.thoughtworks.com/radar/techniques/microservice-envy>
  - Respalda en contra: advierte sobre adoptar muchos servicios por moda y recuerda que se cambia complejidad de desarrollo por complejidad operativa, lo que exige bases de pruebas automatizadas, entrega continua y cultura DevOps.
  - Matiz: está en el anillo Hold y la propia página indica que no forma parte de la edición actual del Radar. La última entrada visible es de noviembre de 2018.

- **[MS-NEWMAN]** "Building Microservices, 2nd Edition", página oficial del libro. Sam Newman. <https://samnewman.io/books/building_microservices_2nd_edition/>
  - Respalda: la existencia de la obra y su índice descrito, que cubre modelado de servicios, estilos de comunicación, sagas frente a transacciones distribuidas (capítulo 6), build, despliegue, observabilidad, seguridad, resiliencia e interfaces de usuario con BFF.
  - Matiz: solo se verificó la página. No la uses para atribuir tesis concretas del libro.

- **[MS-NEWMAN-MIGRACION]** "Monolith To Microservices", página oficial del libro. Sam Newman. <https://samnewman.io/books/monolith-to-microservices/>
  - Respalda: que la obra trata la decisión de migrar, incluido cuándo los microservicios pueden ser mala idea, y la migración incremental con patrones como Strangler Fig (según su índice publicado).

## 2. API Gateway, Backend for Frontend y fachada de borde

- **[MS-GATEWAY]** "Pattern: API Gateway / Backends for Frontends". Chris Richardson, microservices.io. <https://microservices.io/patterns/apigateway.html>
  - Respalda: un punto de entrada que enruta o compone peticiones hacia los servicios, con BFF como variante de un gateway por tipo de cliente.
  - Matiz: lista como inconvenientes otra pieza que desarrollar, desplegar y operar, y un salto de red adicional.

- **[BFF-NEWMAN]** "Pattern: Backends For Frontends". Sam Newman, 2015. <https://samnewman.io/patterns/architectural/bff/>
  - Respalda: un backend por experiencia de usuario, idealmente a cargo del mismo equipo que la interfaz.
  - Matiz: para una aplicación con solo interfaz web, el autor cree que el BFF tiene sentido si hay bastante agregación en el servidor. También expresa dudas sobre poner en el BFF preocupaciones de perímetro como la autenticación.

- **[BFF-RADAR]** "BFF - Backend for frontends". Thoughtworks Technology Radar. <https://www.thoughtworks.com/radar/techniques/bff-backend-for-frontends>
  - Respalda: definir backends distintos según el tipo de cliente, mantenidos por equipos alineados con cada frontend.
  - Matiz: anillo Trial en 2015 y 2016. No está en la edición actual.

- **[BFF-SOUNDCLOUD]** "BFF pattern: How SoundCloud uses backend for frontends". Lukasz Plotnicki, blog de Thoughtworks, 2015. <https://www.thoughtworks.com/insights/blog/bff-soundcloud>
  - Respalda: un caso en el que una API compartida por varios clientes frenaba los cambios y el equipo adoptó BFF.

- **[AWS-RUTEO]** "API routing patterns". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/api-routing.html>
  - Respalda: las tres formas de exponer APIs HTTP que enumera: por nombre de host, por ruta y por cabecera. Solo se leyó la página introductoria.

- **[FOWLER-GATEWAY]** "Gateway". Martin Fowler, 2021. <https://martinfowler.com/articles/gateway-pattern.html>
  - Respalda: un objeto que encapsula el acceso a un sistema o recurso externo y lo traduce a los términos del código propio. Sirve para los clientes de proveedores externos.
  - Matiz: no es el patrón API Gateway de microservicios. No los confundas en PATRONES.md.

## 3. Patrones de diseño GoF

- **[GOF-LIBRO]** "Design Patterns: Elements of Reusable Object-Oriented Software", página editorial. Erich Gamma, Richard Helm, Ralph Johnson y John Vlissides, Addison-Wesley, 1994. <https://www.informit.com/store/design-patterns-elements-of-reusable-object-oriented-9780201633610>
  - Respalda: los datos bibliográficos (ISBN-13 978-0-201-63361-0) y que es un catálogo de 23 patrones.
  - Matiz: no se consultó el texto del libro.

Las entradas siguientes son de Refactoring.Guru. Se leyó la definición inicial de cada patrón.

- **[GOF-FACADE]** "Facade". <https://refactoring.guru/design-patterns/facade>
  - Respalda: una interfaz simplificada para una biblioteca, un framework u otro conjunto complejo de clases.

- **[GOF-STRATEGY]** "Strategy". <https://refactoring.guru/design-patterns/strategy>
  - Respalda: una familia de algoritmos en clases separadas cuyos objetos son intercambiables.

- **[GOF-STATE]** "State". <https://refactoring.guru/design-patterns/state>
  - Respalda: que un objeto cambie su comportamiento cuando cambia su estado interno, en relación con las máquinas de estados finitos.

- **[GOF-OBSERVER]** "Observer". <https://refactoring.guru/design-patterns/observer>
  - Respalda: un mecanismo de suscripción para notificar a varios objetos sobre eventos del objeto observado.
  - Aplicación: úsalo para notificación entre objetos de un mismo proceso. Para eventos entre servicios con intermediario, cita [AWS-PUBSUB].

- **[GOF-ADAPTER]** "Adapter". <https://refactoring.guru/design-patterns/adapter>
  - Respalda: permitir que colaboren objetos con interfaces incompatibles.

- **[GOF-TEMPLATE]** "Template Method". <https://refactoring.guru/design-patterns/template-method>
  - Respalda: el esqueleto de un algoritmo en la superclase, con pasos que las subclases redefinen sin cambiar la estructura.

- **[GOF-BUILDER]** "Builder". <https://refactoring.guru/design-patterns/builder>
  - Respalda: construir objetos complejos paso a paso y producir distintas representaciones con el mismo código de construcción.

- **[GOF-FACTORY-METHOD]** "Factory Method". <https://refactoring.guru/design-patterns/factory-method>
  - Respalda: una interfaz de creación en la superclase que permite a las subclases cambiar el tipo de objeto creado.

- **[GOF-ABSTRACT-FACTORY]** "Abstract Factory". <https://refactoring.guru/design-patterns/abstract-factory>
  - Respalda: crear familias de objetos relacionados sin indicar sus clases concretas.

- **[GOF-FACTORIES]** "Factory Comparison". <https://refactoring.guru/design-patterns/factory-comparison>
  - Respalda: que "Factory" es un término ambiguo y que fábrica simple, método de creación, Factory Method y Abstract Factory son cosas distintas.
  - Aplicación: en PATRONES.md di cuál implementas. Una clase con un `switch` que crea objetos no demuestra por sí sola Factory Method.

- **[AWS-HEXAGONAL]** "Hexagonal architecture pattern". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/hexagonal-architecture.html>
  - Respalda: aislar la lógica de negocio de la infraestructura mediante puertos y adaptadores (propuesta atribuida a Alistair Cockburn).
  - Matiz: es un patrón de arquitectura, complementario al Adapter de GoF y no equivalente.

## 4. Repository y Unit of Work

No los presentes como GoF. Sus páginas dicen que son parte de Patterns of Enterprise Application Architecture, en el sitio de Martin Fowler. Que no estén entre los 23 patrones GoF no se comprobó contra el texto de ese libro: [GOF-LIBRO] solo confirma el número y no lista los nombres.

- **[POEAA-REPOSITORY]** "Repository". Catálogo PoEAA, martinfowler.com. <https://martinfowler.com/eaaCatalog/repository.html>
  - Respalda: mediar entre el dominio y la capa de mapeo de datos con una interfaz similar a una colección de objetos de dominio.
  - Matiz: la página lo sitúa como útil sobre todo con modelos de dominio complejos o muchas consultas.

- **[POEAA-UOW]** "Unit of Work". Catálogo PoEAA, martinfowler.com. <https://martinfowler.com/eaaCatalog/unitOfWork.html>
  - Respalda: llevar la lista de objetos afectados por una transacción de negocio y coordinar la escritura de cambios y los problemas de concurrencia.
  - Aplicación: si el ORM ya cumple esta función, declara que usas la implementación del framework y no la presentes como propia.

## 5. Datos: esquema por servicio, base por servicio y migraciones

- **[MS-DBPS]** "Pattern: Database per service". Chris Richardson, microservices.io. <https://microservices.io/patterns/data/database-per-service.html>
  - Respalda: datos privados de cada servicio, accesibles solo por su API. Admite tablas privadas, esquema privado o servidor de base de datos por servicio, y recomienda barreras como usuarios distintos y permisos.
  - Matiz: esquema por servicio tiene poca sobrecarga y es válido como forma del patrón, pero la privacidad depende de la barrera. Transacciones y consultas entre servicios se vuelven más difíciles.
  - Aplicación: llamarlo "variante débil" es una valoración del proyecto: aísla propiedad y acceso, pero al compartir motor no aísla fallos ni capacidad.

- **[AWS-DBPS]** "Database-per-service pattern". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/modernization-data-persistence/database-per-service.html>
  - Respalda: un almacén propio por microservicio, sin capa de datos compartida, y la ventaja de resiliencia de que una sola base no sea punto único de fallo.
  - Matiz: compartir una instancia no obtiene esa ventaja de resiliencia (inferencia propia).

- **[AWS-BD-COMPARTIDA]** "Shared-database-per-service pattern". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/modernization-data-persistence/shared-database.html>
  - Respalda: que compartir base de datos introduce acoplamiento de desarrollo y de ejecución (por ejemplo, bloqueos que afectan a otro servicio), y las condiciones en las que AWS considera usarlo.
  - Matiz: describe una base compartida. No evalúa específicamente esquemas separados con permisos.

- **[PG-ESQUEMAS]** "Schemas". Documentación de PostgreSQL. <https://www.postgresql.org/docs/current/ddl-schemas.html>
  - Respalda: que por defecto un usuario no accede a objetos de esquemas ajenos sin que se le concedan privilegios como `USAGE`.
  - Aplicación: aplica solo si el motor es PostgreSQL, y no protege si los servicios usan el mismo rol, un propietario o un superusuario. La parte de superusuario es advertencia propia.

- **[FLYWAY-MIGRACIONES]** "Migrations". Redgate Flyway. <https://documentation.red-gate.com/flyway/flyway-concepts/migrations>
  - Respalda: migraciones SQL versionadas en control de versiones y aplicadas en el mismo orden en cada ambiente, con tipos versionados, repetibles y baseline.
  - Matiz: la página sugiere ejecutar `migrate` preferiblemente al arrancar la aplicación. Si el proyecto migra desde el pipeline, justifícalo en un ADR.

- **[FLYWAY-HISTORIAL]** "Flyway schema history table". Redgate Flyway. <https://documentation.red-gate.com/fd/flyway-schema-history-table-273973417.html>
  - Respalda: la tabla de historial que registra migraciones aplicadas, sumas de verificación y resultado, con nombre y esquema configurables.

- **[FLYWAY-ESQUEMA]** "Flyway Default Schema Setting". Redgate Flyway. <https://documentation.red-gate.com/flyway/reference/configuration/flyway-namespace/flyway-default-schema-setting>
  - Respalda: que el esquema por defecto contiene la tabla de historial.

- **[FLYWAY-MULTIESQUEMA]** "January 2021 - Handling multiple schemas in the same database with Flyway". Julia Hayward, documentación de Redgate. <https://documentation.red-gate.com/flyway/flyway-blog/older-posts/january-2021-handling-multiple-schemas-in-the-same-database-with-flyway>
  - Respalda: escenarios de varios esquemas en una base, incluido que cada esquema tenga su propio historial.
  - Matiz: es una entrada de blog de 2021 archivada entre las publicaciones antiguas.

- **[FLYWAY-UNDO]** "Undo". Redgate Flyway. <https://documentation.red-gate.com/flyway/reference/commands/undo>
  - Respalda: el comando `undo` revierte la última migración versionada aplicada, y la página lo marca como función de Flyway Teams.
  - Matiz: si falta la migración de reversa se detiene ahí, y no hay reversa para las migraciones repetibles.

## 6. Mensajería, Publish-Subscribe, SNS y SQS

- **[MS-MENSAJERIA]** "Pattern: Messaging". Chris Richardson, microservices.io. <https://microservices.io/patterns/communication-style/messaging.html>
  - Respalda: comunicación asíncrona por canales, con menor acoplamiento en ejecución y mejor disponibilidad porque el broker retiene mensajes.
  - Matiz: el broker añade complejidad y debe tener alta disponibilidad.

- **[AWS-PUBSUB]** "Publish-subscribe pattern". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/publish-subscribe.html>
  - Respalda: desacoplar publicador y suscriptores mediante un intermediario, tolerando consistencia eventual.
  - Matiz: advierte que en general el patrón no garantiza la entrega a todos los tipos de suscriptor y sugiere colas para persistir mensajes.

- **[FOWLER-EVENTOS]** "What do you mean by 'Event-Driven'?". Martin Fowler, 2017. <https://martinfowler.com/articles/201701-event-driven.html>
  - Respalda: distinguir qué se entiende por "orientado a eventos", como la notificación de eventos.
  - Matiz: la notificación de eventos puede ocultar el flujo lógico completo. También advierte contra usar un evento como orden disfrazada.

- **[AWS-WA-ACOPLAMIENTO]** "REL04-BP02 Implement loosely coupled dependencies". AWS Well-Architected Framework. <https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp02.html>
  - Respalda: interacción mediante interfaces versionadas o intermediarios duraderos, y comunicación asíncrona por colas, streams o flujos cuando no se necesita respuesta inmediata.
  - Matiz: enumera como antipatrón que los componentes compartan una base de datos u otro almacenamiento.

- **[SQS-ESTANDAR]** "Amazon SQS standard queues". AWS. <https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues.html>
  - Respalda: entrega al menos una vez, posibles duplicados y desorden ocasional, con orden solo de mejor esfuerzo.

- **[SQS-AL-MENOS-UNA]** "Amazon SQS at-least-once delivery". AWS. <https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html>
  - Respalda: la posibilidad de recibir de nuevo una copia y la necesidad de que la aplicación sea idempotente.

- **[SQS-VISIBILIDAD]** "Amazon SQS visibility timeout". AWS. <https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html>
  - Respalda: que el mensaje recibido queda invisible temporalmente para otros consumidores, que se elimina tras procesarlo y que el tiempo se puede extender.

- **[SNS-FANOUT]** "Fanout Amazon SNS notifications to Amazon SQS queues for asynchronous processing". AWS. <https://docs.aws.amazon.com/sns/latest/dg/sns-sqs-as-subscriber.html>
  - Respalda: suscribir colas SQS a un tema SNS para que los mensajes persistan y se procesen de forma asíncrona. Muestra el envoltorio JSON con metadatos que SNS entrega por defecto.

- **[SNS-FILTRADO]** "Amazon SNS message filtering". AWS. <https://docs.aws.amazon.com/sns/latest/dg/sns-message-filtering.html>
  - Respalda: que sin política de filtro la suscripción recibe todo, y que la política puede actuar sobre atributos o sobre el cuerpo.

- **[SNS-ALCANCE]** "Amazon SNS subscription filter policy scope". AWS. <https://docs.aws.amazon.com/sns/latest/dg/sns-message-filtering-scope.html>
  - Respalda: el atributo `FilterPolicyScope`, con `MessageAttributes` como valor por defecto y `MessageBody` como alternativa.

- **[SNS-POLITICAS]** "Amazon SNS subscription filter policies". AWS. <https://docs.aws.amazon.com/sns/latest/dg/sns-subscription-filter-policies.html>
  - Respalda: las condiciones de coincidencia y los operadores disponibles.
  - Matiz: crear o cambiar una política puede tardar hasta 15 minutos en surtir efecto por completo.

- **[SNS-RAW]** "Amazon SNS raw message delivery". AWS. <https://docs.aws.amazon.com/sns/latest/dg/sns-large-payload-raw-message-delivery.html>
  - Respalda: con raw message delivery hacia SQS se quitan los metadatos de SNS y el mensaje llega tal como se publicó. Se activa con el atributo de suscripción `RawMessageDelivery`.
  - Matiz: en suscripciones SQS con esta opción se admiten como máximo 10 atributos. SNS descarta los mensajes que superen ese número y los trata como error del lado del cliente.

- **[ELASTICMQ-REPO]** "ElasticMQ", repositorio del proyecto. SoftwareMill. <https://github.com/softwaremill/elasticmq>
  - Respalda: un sistema de colas en memoria con interfaz compatible con SQS, que sigue su semántica, puede correr solo o con Docker y admite persistencia opcional. Un mensaje puede entregarse dos veces, así que los clientes deben ser idempotentes.
  - Matiz: el README dice que implementa un subconjunto de la interfaz de SQS. No es SQS.

## 7. Dead Letter Queue

- **[SQS-DLQ]** "Using dead-letter queues in Amazon SQS". AWS. <https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html>
  - Respalda: apartar mensajes no procesados mediante una política de redrive con `maxReceiveCount`, analizarlos y devolverlos con redrive.
  - Matiz: un `maxReceiveCount` muy bajo manda mensajes a la DLQ antes de tiempo. En colas estándar la expiración cuenta desde el encolado original, por lo que la retención de la DLQ debe ser mayor que la de la cola de origen. Si el orden de una cola FIFO es obligatorio, una DLQ puede romperlo.

- **[SNS-DLQ]** "Amazon SNS dead-letter queues". AWS. <https://docs.aws.amazon.com/sns/latest/dg/sns-dead-letter-queues.html>
  - Respalda: una cola SQS asociada a una suscripción SNS para mensajes que SNS no logra entregar. Sin ella, SNS descarta el mensaje ante errores de cliente o al agotar reintentos por errores de servidor.
  - Aplicación: la DLQ de la suscripción cubre fallos de entrega y la DLQ de la cola cubre fallos de consumo. Decide si necesitas ambas.

## 8. Saga por coreografía, Transactional Outbox e Idempotent Consumer

- **[MS-SAGA]** "Pattern: Saga". Chris Richardson, microservices.io. <https://microservices.io/patterns/data/saga.html>
  - Respalda: una secuencia de transacciones locales con compensaciones, coordinada por coreografía (eventos) u orquestación.
  - Matiz: no hay reversión automática ni aislamiento, así que se necesitan compensaciones y contramedidas. Además, hay que actualizar la base y publicar el evento de forma atómica.

- **[AWS-SAGA-COREOGRAFIA]** "Saga choreography pattern". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga-choreography.html>
  - Respalda: mantener la integridad de datos entre servicios mediante suscripciones a eventos.
  - Matiz: la considera adecuada con pocos participantes. Advierte sobre seguimiento de dependencias, resiliencia más difícil que con orquestación, dependencias cíclicas y doble escritura.

- **[MS-OUTBOX]** "Pattern: Transactional outbox". Chris Richardson, microservices.io. <https://microservices.io/patterns/data/transactional-outbox.html>
  - Respalda: guardar el mensaje en una tabla outbox dentro de la misma transacción y publicarlo después con un proceso retransmisor, sin 2PC.
  - Matiz: el retransmisor puede publicar más de una vez, por lo que el consumidor debe ser idempotente.

- **[MS-POLLING]** "Pattern: Polling publisher". Chris Richardson, microservices.io. <https://microservices.io/patterns/data/polling-publisher.html>
  - Respalda: publicar consultando periódicamente la tabla outbox.
  - Matiz: publicar en orden es complicado con este método.

- **[AWS-OUTBOX]** "Transactional outbox pattern". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html>
  - Respalda: resolver el problema de la doble escritura entre base de datos y notificación.
  - Matiz: puede haber duplicados, así que recomienda registrar los mensajes procesados. También exige atender el orden.

- **[MS-CONSUMIDOR-IDEMPOTENTE]** "Pattern: Idempotent Consumer". Chris Richardson, microservices.io. <https://microservices.io/patterns/communication-style/idempotent-consumer.html>
  - Respalda: registrar en la base de datos los identificadores procesados, por ejemplo en una tabla con clave primaria compuesta por suscriptor y mensaje, para descartar duplicados dentro de la transacción.

- **[FOWLER-RECEPTOR-IDEMPOTENTE]** "Idempotent Receiver". Unmesh Joshi, Patterns of Distributed Systems en martinfowler.com, 2023. <https://martinfowler.com/articles/patterns-of-distributed-systems/idempotent-receiver.html>
  - Respalda: identificar las peticiones de un cliente para ignorar duplicados por reintento y devolver la respuesta guardada.
  - Matiz: trata peticiones entre cliente y servidor. No describe un consumidor de SQS.

## 9. Circuit Breaker y Retry

- **[MS-CIRCUIT-BREAKER]** "Pattern: Circuit Breaker". Chris Richardson, microservices.io. <https://microservices.io/patterns/reliability/circuit-breaker.html>
  - Respalda: tras un umbral de fallos consecutivos, fallar de inmediato durante un periodo y luego dejar pasar peticiones de prueba, para evitar fallos en cascada.

- **[FOWLER-CIRCUIT-BREAKER]** "Circuit Breaker". Martin Fowler, 2014. <https://martinfowler.com/bliki/CircuitBreaker.html>
  - Respalda: envolver la llamada protegida en un objeto que vigila fallos y se abre. Atribuye la popularización del patrón a Michael Nygard en "Release It" y sugiere alertar cuando se abre.

- **[AWS-CIRCUIT-BREAKER]** "Circuit breaker pattern". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/circuit-breaker.html>
  - Respalda: dejar de reintentar contra un servicio que falla repetidamente y detectar cuándo se recupera.

- **[AWS-RETRY]** "Retry with backoff pattern". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/retry-backoff.html>
  - Respalda: reintentar fallos transitorios con espera creciente.
  - Matiz: las operaciones deben ser idempotentes, demasiados reintentos degradan el servicio y ante errores no transitorios conviene fallar rápido.

- **[AWS-WA-REINTENTOS]** "REL05-BP03 Control and limit retry calls". AWS Well-Architected Framework. <https://docs.aws.amazon.com/wellarchitected/latest/framework/rel05-bp03.html>
  - Respalda: backoff exponencial, jitter y límite de intentos o de tiempo, reintentando solo errores que un reintento pueda resolver.
  - Matiz: presenta como antipatrón reintentar en varias capas a la vez y asumir sin comprobarlo que el SDK ya reintenta.

- **[AWS-BUILDERS-TIMEOUTS]** "Timeouts, retries, and backoff with jitter". Marc (autor según la página), AWS Builder Center. <https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter>
  - Respalda: el uso conjunto de timeouts, reintentos, backoff y jitter, y que reintentar por capas multiplica la carga.

- **[AWS-WA-DEGRADACION]** "REL05-BP01 Implement graceful degradation to transform applicable hard dependencies into soft dependencies". AWS Well-Architected Framework. <https://docs.aws.amazon.com/wellarchitected/latest/framework/rel05-bp01.html>
  - Respalda: mantener la función principal, con respuesta reducida pero predecible, cuando una dependencia falla.

## 10. Strangler Fig y Sidecar

- **[FOWLER-STRANGLER]** "Strangler Fig". Martin Fowler, actualizado en 2024. <https://martinfowler.com/bliki/StranglerFigApplication.html>
  - Respalda: modernizar un sistema heredado de forma gradual, moviendo comportamiento al código nuevo.

- **[AWS-STRANGLER]** "Strangler fig pattern". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/strangler-fig.html>
  - Respalda: migrar un monolito a microservicios por extracción incremental para reducir riesgo.
  - Matiz: requiere acceso al código del monolito.

- **[MS-STRANGLER]** "Pattern: Strangler application". Chris Richardson, microservices.io. <https://microservices.io/patterns/refactoring/strangler-application.html>
  - Respalda: construir incrementalmente una aplicación nueva alrededor de la heredada.
  - Aplicación para las tres entradas: es un patrón de migración. Si la plataforma se construye desde cero y no reemplaza ningún sistema, no lo declares como patrón aplicado.

- **[MS-SIDECAR]** "Pattern: Sidecar". microservices.io. <https://microservices.io/patterns/deployment/sidecar.html>
  - Respalda: implementar preocupaciones transversales en un proceso o contenedor junto a la instancia del servicio.
  - Matiz: la página casi solo contiene esa definición. Para argumentar compromisos usa también [AZURE-SIDECAR].

- **[AZURE-SIDECAR]** "Sidecar pattern". Microsoft, Azure Architecture Center. <https://learn.microsoft.com/en-us/azure/architecture/patterns/sidecar>
  - Respalda: componentes en un proceso o contenedor separado que comparten ciclo de vida con la aplicación, con un sidecar por cada instancia.
  - Aplicación: un colector único que atiende a todos los contenedores de un host no cumple esa descripción. Una fuente de Microsoft no figura entre las preferidas, pero es la más completa de las dos revisadas.

## 11. Autenticación en el ALB con OIDC

- **[AWS-ALB-AUTH]** "Authenticate users using an Application Load Balancer". AWS. <https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-authenticate-users.html>
  - Respalda la acción: `authenticate-oidc` y `authenticate-cognito` solo funcionan en listeners HTTPS. El ALB gestiona el flujo de código de autorización y una cookie de sesión. `OnUnauthenticatedRequest` admite `authenticate` (por defecto), `allow` y `deny`.
  - Respalda las cabeceras: `x-amzn-oidc-data` contiene en un JWT los claims obtenidos del endpoint UserInfo. `x-amzn-oidc-accesstoken` y `x-amzn-oidc-identity` van sin firma, en texto plano, y la aplicación no puede verificarlas por sí sola.
  - Respalda la validación: verificar la firma ES256 antes de autorizar; tomar `kid` de la cabecera del JWT y obtener la clave en `https://public-keys.auth.elb.REGION.amazonaws.com/KEY-ID` (GovCloud usa otras direcciones); comprobar que `signer` sea el ARN del ALB esperado; y extraer `sub` del contenido ya validado. La codificación base64url incluye caracteres de relleno.
  - Respalda el aislamiento: recomienda que los destinos solo acepten tráfico del ALB mediante su grupo de seguridad.
  - Matiz: el DNS del proveedor y de sus endpoints debe ser resoluble públicamente y sus certificados deben venir de una autoridad pública de confianza. El ALB usa IPv4 hacia los endpoints de token y UserInfo. Si claims y token de acceso superan 11K, responde con error 500. La cabecera `x-amzn-oidc-data` no es un ID token.
  - Matiz sobre CloudFront: si va delante del ALB, pide reenviar todas las cabeceras de la petición, todas las cadenas de consulta y todas las cookies, y usar el puerto 443 en todo el trayecto. Reenviar todas las cabeceras es lo que evita cachear respuestas autenticadas; si se deja la caché, pide que su duración venza antes que la cookie de sesión.
  - Matiz sobre sesiones: por defecto una petición sin sesión se redirige al proveedor; con `deny`, las llamadas AJAX sin información de autenticación reciben 401. El alcance por defecto es `openid`.
  - Aplicación: en el ejemplo de la página, `exp`, `iss`, `client` y `signer` van en la cabecera del JWT. Comprueba el vencimiento, el emisor y el cliente, y verifica que tu biblioteca JWT admita el relleno. Si autorizas por grupos, confirma que UserInfo los devuelve.

- **[OIDC-CORE]** "OpenID Connect Core 1.0 incorporating errata set 2". OpenID Foundation. <https://openid.net/specs/openid-connect-core-1_0.html>
  - Respalda: que el endpoint UserInfo es un recurso protegido por OAuth 2.0 que devuelve claims del usuario autenticado, al que se accede con el token de acceso y mediante TLS.

- **[AUTHELIA-OIDC]** "OpenID Connect 1.0 Provider". Documentación de Authelia. <https://www.authelia.com/configuration/identity-providers/openid-connect/provider/>
  - Respalda: que Authelia puede actuar como proveedor OpenID Connect y no como relying party.
  - Matiz: el rol de proveedor figura como beta abierta, y la misma página declara que Authelia está certificado por OpenID.

- **[AUTHELIA-CLAIMS]** "OpenID Connect 1.0 Claims". Documentación de Authelia. <https://www.authelia.com/integration/openid-connect/openid-connect-1.0-claims/>
  - Respalda: `sub` es un UUID v4 ligado a la persona. `preferred_username` lleva el nombre de usuario y `groups` sus grupos, y por defecto ambos se entregan en UserInfo según el alcance concedido.
  - Matiz: la combinación de `iss` y `sub` es la forma admitida de vincular una cuenta. `preferred_username` y `email` solo deberían usarse para crear una cuenta nueva.

## 12. Forward auth con Caddy y Authelia, y directorio con lldap

- **[CADDY-FORWARD-AUTH]** "forward_auth (Caddyfile directive)". Documentación de Caddy. <https://caddyserver.com/docs/caddyfile/directives/forward_auth>
  - Respalda: Caddy envía una petición GET de comprobación; ante una respuesta 2xx copia las cabeceras de `copy_headers` y continúa, y ante otra respuesta la devuelve al cliente. Muestra la configuración con Authelia.

- **[CADDY-CVE-COPIA]** "Caddy forward_auth copy_headers Does Not Strip Client-Supplied Headers, Allowing Identity Injection and Privilege Escalation" (GHSA-7r4p-vjf4-gxv4, CVE-2026-30851). Proyecto Caddy. <https://github.com/caddyserver/caddy/security/advisories/GHSA-7r4p-vjf4-gxv4>
  - Respalda: en versiones desde 2.10.0 y anteriores a 2.11.2, una cabecera de identidad enviada por el cliente podía llegar al backend si el servicio de autenticación no la devolvía. Corregido en 2.11.2.

- **[CADDY-CVE-FASTCGI]** "FastCGI header normalization bypass in forward_auth copy_headers" (GHSA-f59h-q822-g45g, CVE-2026-52845). Proyecto Caddy. <https://github.com/caddyserver/caddy/security/advisories/GHSA-f59h-q822-g45g>
  - Respalda: la existencia de un segundo aviso relacionado. Su detalle se comprobó en el registro OSV, <https://api.osv.dev/v1/vulns/CVE-2026-52845>: con `php_fastcgi`, un alias con guion bajo podía suplantar la cabecera de identidad. Corregido en 2.11.4.
  - Aplicación: fija como mínimo Caddy 2.11.5, por [CADDY-AVISO-CONEXION], y revisa avisos posteriores en [CADDY-AVISOS]. El 2026-12-01 la página de la última versión, <https://github.com/caddyserver/caddy/releases/latest>, apuntaba a 2.11.9, así que prefiere la versión estable más reciente.

- **[CADDY-AVISO-CONEXION]** "Connection created for the wrong upstream for forward_auth + reverse_proxy" (GHSA-6365-7ppr-5r92). Proyecto Caddy. <https://github.com/caddyserver/caddy/security/advisories/GHSA-6365-7ppr-5r92>
  - Respalda: con `forward_auth` y `reverse_proxy` en el mismo manejador, una petición podía salir por la conexión del otro destino. El informe describe respuestas 404 inesperadas y advierte que la comprobación de acceso podría darse por aprobada si el destino equivocado respondiera 200. El aviso marca como afectadas las versiones anteriores a 2.11.5 y como corregida la 2.11.5, con severidad moderada y sin CVE conocido.
  - Matiz: quien lo reportó dice que la 2.10.2 no estaba afectada.

- **[CADDY-AVISOS]** "Security Advisories". Proyecto Caddy. <https://github.com/caddyserver/caddy/security/advisories>
  - Respalda: la lista de avisos de seguridad que publica el proyecto, con su severidad y fecha. El 2026-12-01 la primera página incluía avisos publicados hasta el 4 de noviembre de 2026.
  - Matiz: solo se leyó la primera página y no cada aviso. La lista cambia, así que revísala al cambiar de versión.

- **[CADDY-OPCIONES]** "Global options (Caddyfile)", opciones `expected_underscore_headers` y `expected_dot_headers`. Documentación de Caddy. <https://caddyserver.com/docs/caddyfile/options#expected-underscore-headers>
  - Respalda: por defecto Caddy descarta las cabeceras entrantes cuyo nombre tiene guion bajo o punto, porque en backends CGI, FastCGI o PHP pueden confundirse con cabeceras legítimas. Esas dos opciones permiten conservar nombres concretos.
  - Matiz: las dos opciones figuran como experimentales.

- **[CADDY-HTTPS-LOCAL]** "Automatic HTTPS", sección de HTTPS local. Documentación de Caddy. <https://caddyserver.com/docs/automatic-https#local-https>
  - Respalda: para nombres locales Caddy firma con una autoridad propia, sin ACME ni validación por DNS. El certificado solo es de confianza donde esté instalada la raíz.
  - Matiz: Caddy intenta instalar la raíz en el almacén de confianza del sistema, algo que se puede desactivar, y la documentación avisa que esa instalación no está garantizada, en especial en contenedores. La confianza depende además de que la llave raíz no se filtre.

- **[CADDY-REVERSE-PROXY]** "reverse_proxy (Caddyfile directive)". Documentación de Caddy. <https://caddyserver.com/docs/caddyfile/directives/reverse_proxy>
  - Respalda: que Caddy pasa por defecto las cabeceras entrantes con excepciones, e ignora los valores `X-Forwarded-For`, `X-Forwarded-Proto` y `X-Forwarded-Host` de clientes no declarados en `trusted_proxies`.
  - Matiz: no supongas que esa protección alcanza a las cabeceras de identidad como `Remote-User`.

- **[CADDY-REQUEST-HEADER]** "request_header (Caddyfile directive)". Documentación de Caddy. <https://caddyserver.com/docs/caddyfile/directives/request_header>
  - Respalda: cómo establecer, añadir, borrar o reemplazar cabeceras de la petición.

- **[AUTHELIA-CADDY]** "Caddy". Integración documentada por Authelia. <https://www.authelia.com/integration/proxies/caddy/>
  - Respalda: la integración oficial con `forward_auth`, el URI `/api/authz/forward-auth` y las cabeceras `Remote-User`, `Remote-Groups`, `Remote-Email` y `Remote-Name`.
  - Matiz: el ejemplo de proxies de confianza no es para producción. No confíes en subredes completas si contienen otros servicios.

- **[AUTHELIA-AUTHZ]** "Proxy Authorization". Referencia de Authelia. <https://www.authelia.com/reference/guides/proxy-authorization/>
  - Respalda: el endpoint ForwardAuth que usa Caddy y los metadatos que lee de las cabeceras `X-Forwarded-*`.

- **[AUTHELIA-ACCESO]** "Access Control", configuración. Documentación de Authelia. <https://www.authelia.com/configuration/security/access-control/#rule-matching-concept-2-subject-criteria-requires-authentication>
  - Respalda: las reglas se evalúan en orden y manda la primera que coincide; si ninguna coincide se aplica `default_policy`. Una regla con criterio `subject` necesita que la persona se autentique para saber si coincide.
  - Matiz: esas reglas no pueden usar la política `bypass`.

- **[AUTHELIA-POLITICAS]** "OpenID Connect 1.0 Provider", sección `authorization_policies`. Documentación de Authelia. <https://www.authelia.com/configuration/identity-providers/openid-connect/provider/#authorization_policies>
  - Respalda: políticas de autorización propias que se asignan a clientes OIDC, con reglas en orden y los resultados `one_factor`, `two_factor` o `deny`. Son distintas de las reglas de control de acceso.
  - Matiz: recomienda en general que el control por roles lo haga la aplicación a partir de los claims, y que estas políticas no suplan a una aplicación sin control de acceso básico.

- **[AUTHELIA-TRUSTED-HEADER]** "Trusted Header SSO". Documentación de Authelia. <https://www.authelia.com/integration/trusted-header-sso/introduction/>
  - Respalda: el significado de las cabeceras `Remote-*`, que deben reenviarse al backend por una red de confianza y no al navegador, y la recomendación de restringir las redes de origen en la aplicación.

- **[AUTHELIA-FORWARDED]** "Forwarded Headers". Documentación de Authelia. <https://www.authelia.com/integration/proxies/forwarded-headers/>
  - Respalda: que las cabeceras `X-Forwarded-*` que recibe Authelia deben venir de fuentes confiables, y que el proxy debe quitar o reemplazar las enviadas por clientes.

- **[AUTHELIA-VALIDACION]** "Validating Forwarded Authentication". Referencia de Authelia. <https://www.authelia.com/reference/guides/validating-forwarded-authentication/>
  - Respalda: pruebas que repetir tras cambiar la configuración, incluida la verificación de que un `X-Forwarded-For` falsificado no salte reglas de red.
  - Aplicación: añade una prueba propia que envíe `Remote-User` y `Remote-Groups` falsos.

- **[AUTHELIA-LLDAP]** "LLDAP". Integración documentada por Authelia. <https://www.authelia.com/integration/ldap/lldap/>
  - Respalda: que Authelia soporta lldap, con `implementation: 'lldap'` y un usuario de servicio.
  - Matiz: las contraseñas del ejemplo son de muestra y la guía pide adaptar los valores.

- **[LLDAP-REPO]** "lldap: Light LDAP implementation". Proyecto lldap. <https://github.com/lldap/lldap>
  - Respalda: un servidor ligero de autenticación y gestión de usuarios con una interfaz LDAP simplificada, que usa SQLite por defecto y admite MySQL/MariaDB o PostgreSQL.
  - Matiz: el proyecto aclara que no es un servidor LDAP completo y que algunos servicios no son compatibles.

## 13. REST y métodos HTTP

- **[REST-FIELDING]** "Representational State Transfer (REST)", capítulo 5 de la disertación. Roy Fielding. <https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm>
  - Respalda: REST como estilo arquitectónico para sistemas hipermedia distribuidos, definido por restricciones.
  - Aplicación: usar verbos HTTP y JSON no demuestra que se cumplan todas las restricciones. Si no usas hipermedia, di "API HTTP al estilo REST".

- **[IETF-RFC9110]** "RFC 9110: HTTP Semantics". IETF. <https://www.rfc-editor.org/rfc/rfc9110.html>
  - Respalda: la semántica de GET, POST, PUT y DELETE; los métodos seguros; y que PUT, DELETE y los seguros son idempotentes. Un cliente no debería reintentar automáticamente un método no idempotente sin algún medio para saber que es seguro hacerlo o que la petición original no se aplicó.
  - Matiz: PUT pide crear o reemplazar el estado del recurso con la representación enviada. Para cambios parciales menciona apuntar a otro recurso o usar un método definido para eso, como PATCH.
  - Matiz: la idempotencia se refiere al efecto solicitado en el servidor, y las respuestas repetidas pueden diferir.

- **[IETF-RFC5789]** "RFC 5789: PATCH Method for HTTP". IETF. <https://www.rfc-editor.org/rfc/rfc5789.html>
  - Respalda: PATCH no es seguro ni idempotente por definición, aunque una petición concreta puede diseñarse para ser idempotente.

## 14. Cabeceras, identificador de petición y trazas

- **[IETF-RFC6648]** "RFC 6648: Deprecating the 'X-' Prefix and Similar Constructs in Application Protocols" (BCP 178). P. Saint-Andre, D. Crocker y M. Nottingham, IETF, 2012. <https://www.rfc-editor.org/rfc/rfc6648.html>
  - Respalda: quien crea parámetros nuevos no debería prefijarlos con `X-`, y las implementaciones no deben deducir el estado de un parámetro por ese prefijo.
  - Matiz: no recomienda ni conservar ni renombrar los `X-` existentes, no prohíbe parámetros privados y no anula especificaciones que ya exijan el prefijo.
  - Aplicación: no crees cabeceras propias con `X-`. Mantener `X-Request-Id`, o consumir `X-Forwarded-*` y `x-amzn-oidc-*`, se justifica como interoperabilidad con herramientas existentes.

- **[HTTP-NOMBRES]** RFC 9110, sección 16.3.2.1, "Considerations for New Field Names". IETF. <https://www.rfc-editor.org/rfc/rfc9110.html#section-16.3.2.1>
  - Respalda: los nombres nuevos no deberían llevar `X-`; para campos de uso limitado sugiere un prefijo con el nombre o abreviatura del uso.

- **[IANA-CAMPOS]** "Hypertext Transfer Protocol (HTTP) Field Name Registry". IANA. <https://www.iana.org/assignments/http-fields/http-fields.xhtml>
  - Respalda: `traceparent` y `tracestate` figuran como campos permanentes y `Forwarded` también (RFC 7239). En la búsqueda de texto realizada no aparecieron `X-Request-ID` ni `Idempotency-Key`.

- **[REQID-HEROKU]** "HTTP Request IDs". Heroku Dev Center. <https://devcenter.heroku.com/articles/http-request-id>
  - Respalda: el uso de `X-Request-ID` para correlacionar registros. El router lo genera y también acepta uno del cliente si cumple longitud (20 a 200) y caracteres permitidos.
  - Matiz: es la convención de un proveedor, no un estándar.

- **[REQID-ENVOY]** "HTTP header manipulation". Documentación de Envoy. <https://www.envoyproxy.io/docs/envoy/latest/configuration/http/http_conn_man/headers>
  - Respalda: Envoy usa `x-request-id` para registro y trazado, lo genera y sanea en peticiones de origen externo, y pide que las aplicaciones lo propaguen.
  - Matiz: su política sobre valores externos difiere de la de Heroku. El proyecto debe decidir si confía en el valor entrante.

- **[REQID-CADDY]** Código fuente de Caddy, `modules/caddyhttp/app.go`. Proyecto Caddy. <https://raw.githubusercontent.com/caddyserver/caddy/master/modules/caddyhttp/app.go>
  - Respalda: la existencia del marcador `{http.request.uuid}` como identificador único de petición.
  - Matiz: se verificó en la rama de desarrollo, no en una versión fijada.

- **[W3C-TRACE]** "Trace Context". W3C Recommendation, 23 de noviembre de 2021. <https://www.w3.org/TR/trace-context/>
  - Respalda: el formato de `traceparent` versión 00: versión, `trace-id` de 32 caracteres hexadecimales en minúscula, `parent-id` de 16 y `trace-flags` de 2, separados por guiones. Los identificadores en ceros no son válidos.
  - Matiz: `traceparent` y `tracestate` no deben usarse para datos personales o sensibles.

- **[W3C-TRACE-2]** "Trace Context Level 2". W3C. <https://www.w3.org/TR/trace-context-2/>
  - Respalda: la existencia del nivel 2.
  - Matiz: la versión abierta es un borrador de Candidate Recommendation de marzo de 2024. Cita [W3C-TRACE] como recomendación estable.

- **[OTEL-PROPAGACION]** "Context propagation". OpenTelemetry. <https://opentelemetry.io/docs/concepts/context-propagation/>
  - Respalda: la propagación de contexto entre servicios, el uso de `traceparent` de W3C en el ejemplo HTTP y la correlación de trazas, métricas y registros.

- **[MS-TRAZADO]** "Pattern: Distributed tracing". Chris Richardson, microservices.io. <https://microservices.io/patterns/observability/distributed-tracing.html>
  - Respalda: asignar un identificador a cada petición externa, pasarlo a los servicios involucrados e incluirlo en todos los registros.
  - Aplicación: un identificador de correlación en logs no equivale a trazado distribuido completo si no registras operaciones y tiempos.

## 15. Errores HTTP

- **[IETF-RFC9457]** "RFC 9457: Problem Details for HTTP APIs". M. Nottingham, E. Wilde y S. Dalal, IETF, 2023. <https://www.rfc-editor.org/rfc/rfc9457.html>
  - Respalda: un formato de error legible por máquinas, `application/problem+json`, con miembros como `type`, `title`, `status`, `detail` e `instance`. El consumidor usa `type` como identificador principal del problema.
  - Matiz: reemplaza a la RFC 7807. No cites la anterior como vigente.

## 16. Llaves de idempotencia

- **[IETF-IDEMPOTENCIA]** "The Idempotency-Key HTTP Header Field", draft-ietf-httpapi-idempotency-key-header-09. J. Jena, S. Dalal y D. Tishkin, grupo HTTPAPI del IETF, 21 de noviembre de 2026. <https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/>
  - Respalda la llave: la genera el cliente para reintentar de forma segura métodos como POST o PATCH; no se reutiliza con otro contenido; se recomienda un UUID u otro valor aleatorio; el servidor puede definir caducidad y huella del contenido, y debería documentarlas.
  - Respalda las respuestas: 400 si falta una llave obligatoria, 422 si se reutiliza con otro contenido (detectable si hay huella) y 409 si el original sigue en proceso. Los ejemplos usan RFC 9457 o la cabecera `Link`.
  - Matiz: es trabajo en curso, expira el 25 de mayo de 2027 y puede cambiar. El valor es una cadena de Structured Fields (RFC 9651), por lo que en la cabecera va entre comillas. Si aceptas un UUID sin comillas, declara la desviación.

- **[AWS-WA-IDEMPOTENCIA]** "REL04-BP04 Make mutating operations idempotent". AWS Well-Architected Framework. <https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp04.html>
  - Respalda: hacer idempotentes las operaciones que modifican estado, tanto en APIs como en consumidores de eventos.
  - Matiz: advierte contra usar marcas de tiempo como llaves, guardar contenidos completos sin necesidad y aplicar idempotencia de forma indiscriminada.

- **[AWS-BUILDERS-IDEMPOTENCIA]** "Making retries safe with idempotent APIs". Malcolm Featonby, Amazon Builders' Library. <https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/>
  - Respalda: un identificador de petición aportado por el llamador para reconocer duplicados del mismo llamador sin adivinar su intención.

## 17. Trunk-based development, promoción de imágenes y GitHub

Ninguna de estas fuentes describe por sí sola el flujo completo del proyecto. La combinación es una decisión propia (ver la sección 25).

- **[TBD-INTRO]** "Introduction". Trunk Based Development, sitio de Paul Hammant. <https://trunkbaseddevelopment.com/>
  - Respalda: colaborar en una sola rama principal evitando otras ramas de larga vida; las ramas cortas sirven para revisión y CI.
  - Matiz: indica que esas ramas cortas no son para crear ni publicar artefactos antes de integrar en el tronco. La autoría de Paul Hammant se confirma en [FOWLER-RAMAS].

- **[TBD-RAMAS-CORTAS]** "Short-Lived Feature Branches". <https://trunkbaseddevelopment.com/short-lived-feature-branches/>
  - Respalda: ramas de un par de días como máximo, de una persona (o dos en programación en pareja), que se integran y se borran.

- **[TBD-RELEASE]** "Branch for release". <https://trunkbaseddevelopment.com/branch-for-release/>
  - Respalda: crear ramas de release solo cuando haga falta y tarde, y que los equipos de entrega continua de alto ritmo pueden prescindir de ellas y corregir hacia adelante.

- **[TBD-ERRORES]** "You're doing it wrong". <https://trunkbaseddevelopment.com/youre-doing-it-wrong/>
  - Respalda: llamar "trunk" a una rama no basta; ramas compartidas o que duran más de un par de días no son este modelo, y los errores se corrigen en el tronco antes de llevarlos a una rama de release.

- **[TBD-CD]** "Continuous Delivery". <https://trunkbaseddevelopment.com/continuous-delivery/>
  - Respalda: la entrega continua como práctica sobre la integración continua que redespliega automáticamente un build probado en un ambiente de pruebas.

- **[FOWLER-RAMAS]** "Patterns for Managing Source Code Branches". Martin Fowler. <https://martinfowler.com/articles/branching-patterns.html>
  - Respalda: la relación entre integración continua, trunk-based development y otras políticas de ramas.
  - Matiz: considera las ramas por ambiente un sustituto pobre de la configuración y, si se usan, algo que conviene eliminar con prioridad.

- **[FOWLER-PIPELINE]** "Deployment Pipeline". Martin Fowler, 2013. <https://martinfowler.com/bliki/DeploymentPipeline.html>
  - Respalda: etapas que aumentan la confianza, en las que normalmente la primera genera los binarios para las siguientes, con posibles aprobaciones manuales.

- **[12F-BUILD]** "Build, release, run". The Twelve-Factor App. <https://12factor.net/build-release-run>
  - Respalda: separar build, release (build más configuración del despliegue) y ejecución, con releases identificadas e inmutables.

- **[DOCKER-DIGEST]** "docker image pull". Documentación de Docker. <https://docs.docker.com/reference/cli/docker/image/pull/>
  - Respalda: obtener una imagen por digest fija exactamente la versión, mientras que una etiqueta puede apuntar después a otro contenido.

- **[ECR-INMUTABLE]** "Preventing image tags from being overwritten in Amazon ECR". AWS. <https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html>
  - Respalda: activar inmutabilidad para que no se sobrescriban etiquetas.
  - Matiz: la página también describe exclusiones, así que revisa la configuración exacta.

- **[GH-AMBIENTES]** "Deployment environments". GitHub Docs. <https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments>
  - Respalda: ambientes con aprobación, restricción de ramas, reglas de protección y secretos propios.

- **[GH-AMBIENTES-REGLAS]** "Deployments and environments". GitHub Docs. <https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments>
  - Respalda: las reglas de protección, como revisores obligatorios.
  - Matiz: en GitHub Free, Pro y Team, los revisores obligatorios solo están disponibles en repositorios públicos.

- **[GH-AMBIENTES-GESTION]** "Managing environments for deployment". GitHub Docs. <https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments>
  - Respalda: cómo configurar ambientes.
  - Matiz: los usuarios de GitHub Free solo pueden configurarlos en repositorios públicos. Pro y Team permiten hacerlo en privados, sin que eso habilite todas las reglas (ver la entrada anterior).

- **[GH-RULESETS]** "About rulesets". GitHub Docs. <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets>
  - Respalda: conjuntos de reglas para controlar la interacción con ramas y etiquetas.
  - Matiz: con GitHub Free están en repositorios públicos; en privados requieren un plan de pago de los que enumera la página.

- **[GH-OIDC-AWS]** "Configuring OpenID Connect in Amazon Web Services". GitHub Docs. <https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws>
  - Respalda: acceder a AWS desde GitHub Actions sin guardar credenciales de larga vida.
  - Matiz: hay que definir al menos una condición de confianza para que otros repositorios no obtengan acceso.

- **[GH-DOCKER]** "Publishing Docker images". GitHub Docs. <https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images>
  - Respalda: un workflow que construye y publica imágenes Docker en un registro.

- **[GH-REUSABLES]** "Reuse workflows". GitHub Docs. <https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows>
  - Respalda: crear y llamar workflows reutilizables, incluido el paso de secretos.

- **[CC-ES]** "Commits Convencionales 1.0.0". conventionalcommits.org. <https://www.conventionalcommits.org/es/v1.0.0/>
  - Respalda: la estructura `<tipo>[ámbito opcional]: <descripción>`, la relación de `fix` y `feat` con PATCH y MINOR de SemVer, y la marca de cambios de ruptura (MAJOR) con `!` o `BREAKING CHANGE:`.

## 18. Terraform

- **[TF-ESTRUCTURA]** "Standard Module Structure". HashiCorp Developer. <https://developer.hashicorp.com/terraform/language/modules/develop/structure>
  - Respalda: módulo raíz con `main.tf`, `variables.tf` y `outputs.tf`, README, licencia, submódulos en `modules/` y ejemplos en `examples/`. Variables y salidas deben describirse.
  - Matiz: está planteada para módulos reutilizables distribuidos en repositorios separados, y solo el módulo raíz es obligatorio. En un monorepo, di que adoptas sus convenciones.

- **[TF-COMPOSICION]** "Module Composition". HashiCorp Developer. <https://developer.hashicorp.com/terraform/language/modules/develop/composition>
  - Respalda: preferir, en la mayoría de los casos, un árbol de módulos plano con un solo nivel de hijos y componerlos conectando entradas y salidas.

- **[TF-ESTILO]** "Style Guide". HashiCorp Developer. <https://developer.hashicorp.com/terraform/language/style>
  - Respalda: convenciones de estilo y organización, incluida la rama principal como fuente de verdad para todos los ambientes.
  - Matiz: para `required_version` y `required_providers` recomienda un archivo `terraform.tf`, y `providers.tf` para los proveedores. Usar `versions.tf` se aparta de esa recomendación.
  - Matiz: su consejo de un workspace por ambiente se dirige a usuarios de HCP Terraform y Terraform Enterprise. No lo confundas con los workspaces de la CLI.

- **[TF-WORKSPACES]** "State: Workspaces". HashiCorp Developer. <https://developer.hashicorp.com/terraform/language/state/workspaces>
  - Respalda: varios estados para una misma configuración con los workspaces de la CLI.
  - Matiz: no son apropiados para descomponer el sistema ni para despliegues que requieran credenciales y controles de acceso separados.

- **[TFAWS-ORG]** "Terraform AWS modules". Organización terraform-aws-modules en GitHub. <https://github.com/terraform-aws-modules>
  - Respalda: la existencia de la colección de módulos de Terraform para recursos de AWS.

- **[TFAWS-SQS]** "terraform-aws-sqs". terraform-aws-modules. <https://github.com/terraform-aws-modules/terraform-aws-sqs>
  - Respalda: un módulo para SQS con ejemplos de DLQ (`create_dlq`, `redrive_policy`) y de suscripción a SNS.
  - Matiz: no copies sus políticas de ejemplo sin revisar principales y condiciones. Fija la versión del módulo.

- **[TFAWS-SNS]** "terraform-aws-sns". terraform-aws-modules. <https://github.com/terraform-aws-modules/terraform-aws-sns>
  - Respalda: la existencia de un módulo para recursos SNS.

- **[TFAWS-ALB]** "terraform-aws-alb". terraform-aws-modules. <https://github.com/terraform-aws-modules/terraform-aws-alb>
  - Respalda: la existencia de un módulo para ALB y NLB. No se verificó aquí su soporte de `authenticate-oidc`.

- **[TF-TEMPLATEFILE]** "templatefile Function". HashiCorp Developer. <https://developer.hashicorp.com/terraform/language/functions/templatefile>
  - Respalda: `templatefile` lee un archivo y lo renderiza como plantilla con las variables que recibe.

## 19. Modelo C4

- **[C4-INICIO]** "C4 model". Simon Brown. <https://c4model.com/>
  - Respalda: abstracciones jerárquicas (sistemas, contenedores, componentes y código), sus diagramas, diagramas de apoyo, e independencia de notación y herramienta.

- **[C4-DIAGRAMAS]** "Diagrams". Simon Brown. <https://c4model.com/diagrams>
  - Respalda: los diagramas de contexto, contenedores, componentes y código, más los de panorama, dinámico y despliegue.
  - Matiz: la guía del diagrama de contenedores, <https://c4model.com/diagrams/container>, dice que ese diagrama cuenta muy poco del despliegue y que eso se muestra mejor con un diagrama de despliegue por ambiente.

## 20. Registros de decisiones de arquitectura (ADR)

- **[ADR-NYGARD]** "Documenting Architecture Decisions". Michael Nygard, blog de Cognitect, 2011. <https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions>
  - Respalda: un registro corto por decisión significativa con título, contexto, decisión, estado y consecuencias de todo signo; numeración secuencial; archivo en el repositorio; y conservar las decisiones reemplazadas marcadas como tales.

- **[ADR-FOWLER]** "Architecture Decision Record". Martin Fowler, 2026. <https://martinfowler.com/bliki/ArchitectureDecisionRecord.html>
  - Respalda: documentos breves que explican contexto, decisión y ramificaciones, con alternativas y compromisos; una decisión aceptada se reemplaza en vez de reescribirse.

- **[ADR-AWS]** "Architectural decision record process". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html>
  - Respalda: ciclo de vida de los ADR, inmutabilidad tras la aceptación y contenido mínimo de contexto, decisión y consecuencias.

- **[ADR-RADAR]** "Lightweight Architecture Decision Records". Thoughtworks Technology Radar. <https://www.thoughtworks.com/radar/techniques/lightweight-architecture-decision-records>
  - Respalda: registrar decisiones con contexto y consecuencias, preferiblemente en control de versiones junto al código.

- **[ADR-ORG]** "Architectural Decision Records (ADRs)". Organización adr en GitHub. <https://adr.github.io/>
  - Respalda: las definiciones de decisión de arquitectura, requisito significativo, ADR y registro de decisiones.

## 21. Escenarios de atributos de calidad (SEI)

- **[SEI-QAW]** "Quality Attribute Workshops (QAWs), Third Edition" (CMU/SEI-2003-TR-016). M. Barbacci, R. Ellison, A. Lattanze, J. Stafford, C. Weinstock y W. Wood, SEI, 2003. <https://www.sei.cmu.edu/library/quality-attribute-workshops-qaws-third-edition/>
  - Informe en PDF: <https://www.sei.cmu.edu/documents/716/2003_005_001_14249.pdf>
  - Respalda: usar escenarios priorizados y refinados para descubrir atributos de calidad. El refinamiento recoge estímulo, respuesta, fuente del estímulo, ambiente, artefacto estimulado y medida de respuesta, y los relaciona con metas de negocio.

- **[SEI-ATRIBUTOS]** "Quality Attributes" (CMU/SEI-95-TR-021). SEI. <https://www.sei.cmu.edu/library/quality-attributes/>
  - Respalda: relacionar los atributos de calidad con la arquitectura para razonar sobre compromisos (según el resumen publicado).

- **[SEI-RAZONAMIENTO]** "Reasoning About Software Quality Attributes". Colección del SEI. <https://www.sei.cmu.edu/library/reasoning-about-software-quality-attributes/>
  - Respalda: que los requisitos de calidad influyen mucho en la arquitectura y se caracterizan mediante escenarios generales (según el resumen de la colección).

## 22. Archivos: URL prefirmadas y SeaweedFS

- **[S3-PREFIRMADAS]** "Download and upload objects with presigned URLs". AWS. <https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html>
  - Respalda: acceso temporal para cargar o descargar un objeto sin entregar credenciales de AWS, limitado por los permisos de quien firma.
  - Matiz: funciona como token al portador; se puede usar varias veces hasta que expire; una carga sobre una llave existente reemplaza el objeto (la versión anterior puede conservarse según la configuración del bucket, observación propia); y con credenciales temporales caduca cuando ellas caducan, aunque se haya pedido más tiempo. La caducidad se evalúa al iniciar la petición HTTP.

- **[S3-CARGA]** "Uploading objects with presigned URLs". AWS. <https://docs.aws.amazon.com/AmazonS3/latest/userguide/PresignedUrlUploadObject.html>
  - Respalda: la carga de objetos mediante URL prefirmada.

- **[SEAWEED-REPO]** "SeaweedFS". Proyecto SeaweedFS. <https://github.com/seaweedfs/seaweedfs>
  - Respalda: un sistema de almacenamiento distribuido con API compatible con S3. El texto de licencia del README es Apache 2.0.
  - Matiz: el proyecto distingue además una edición Enterprise.

- **[MINIO-REPO]** "minio". Repositorio del proyecto MinIO. <https://github.com/minio/minio>
  - Respalda: el repositorio figura archivado desde el 25 de abril de 2026, en solo lectura, y su README avisa que ya no se mantiene y da instrucciones para compilar desde el código.
  - Matiz: la página no dice nada sobre la disponibilidad de imágenes de contenedor ya publicadas.

- **[SEAWEED-S3]** "Amazon S3 API", wiki. Proyecto SeaweedFS. <https://github.com/seaweedfs/seaweedfs/wiki/Amazon-S3-API>
  - Respalda: la tabla de operaciones soportadas, incluidas las URL prefirmadas, y las diferencias con Amazon S3.
  - Matiz: la compatibilidad no es total. Prueba tu flujo en SeaweedFS y en S3.

- **[SEAWEED-CLI]** "AWS CLI with SeaweedFS", wiki. Proyecto SeaweedFS. <https://github.com/seaweedfs/seaweedfs/wiki/AWS-CLI-with-SeaweedFS>
  - Respalda: el uso de AWS CLI contra SeaweedFS, incluida la generación de URL prefirmadas.

## 23. Observabilidad: registros hacia Loki, Alloy, Grafana y Prometheus

- **[MS-LOGS]** "Pattern: Log aggregation". microservices.io. <https://microservices.io/patterns/observability/application-logging.html>
  - Respalda: centralizar los registros de las instancias para buscarlos, analizarlos y crear alertas.
  - Matiz: un volumen alto requiere infraestructura considerable.

- **[LOKI-VISION]** "Loki overview". Grafana Labs. <https://grafana.com/docs/loki/latest/get-started/overview/>
  - Respalda: un sistema de agregación de registros que indexa etiquetas y metadatos de cada flujo, no el contenido.

- **[LOKI-ETIQUETAS]** "Label best practices". Grafana Labs. <https://grafana.com/docs/loki/latest/get-started/labels/bp-labels/>
  - Respalda: etiquetas estáticas de valores acotados (aplicación, ambiente) y uso moderado de etiquetas dinámicas, porque demasiadas combinaciones perjudican el rendimiento.
  - Aplicación: no uses como etiqueta el identificador de petición, de traza o de usuario.

- **[LOKI-METADATOS]** "What is structured metadata". Grafana Labs. <https://grafana.com/docs/loki/latest/get-started/labels/structured-metadata/>
  - Respalda: adjuntar metadatos de alta cardinalidad sin indexarlos.
  - Matiz: la documentación limita su uso recomendado a situaciones concretas, como la ingesta en formato OpenTelemetry.

- **[LOKI-ALLOY]** "Ingesting logs to Loki using Alloy". Grafana Labs. <https://grafana.com/docs/loki/latest/send-data/alloy/>
  - Respalda: Alloy como método principal recomendado para enviar registros a Loki, con componentes de recolección, transformación y escritura.

- **[LOKI-PROMTAIL]** "Promtail agent". Grafana Labs. <https://grafana.com/docs/loki/latest/send-data/promtail/>
  - Respalda: Promtail terminó su vida útil el 2 de marzo de 2026 y el desarrollo continúa en Alloy.

- **[ALLOY-INICIO]** "Grafana Alloy". Grafana Labs. <https://grafana.com/docs/alloy/latest/>
  - Respalda: un colector de telemetría que Grafana presenta como distribución neutral del OTel Collector, capaz de procesar y exportar varias señales.

- **[ALLOY-DOCKER]** "loki.source.docker". Grafana Labs. <https://grafana.com/docs/alloy/latest/reference/components/loki/loki.source.docker/>
  - Respalda: leer registros de contenedores Docker y reenviarlos a otros componentes `loki.*`.
  - Aplicación: el acceso al daemon o socket de Docker es privilegiado y debe tratarse en las decisiones de seguridad. Además, confirma cómo se recolecta en el ambiente de AWS, que esta fuente no cubre.

- **[GRAFANA-PROVISION]** "Provision Grafana". Grafana Labs. <https://grafana.com/docs/grafana/latest/administration/provisioning/>
  - Respalda: definir fuentes de datos en archivos YAML de aprovisionamiento.

- **[GRAFANA-LOKI]** "Loki data source". Grafana Labs. <https://grafana.com/docs/grafana/latest/datasources/loki/>
  - Respalda: Grafana incluye soporte para consultar y visualizar registros de Loki.

- **[CADDY-LOG]** "log (Caddyfile directive)". Documentación de Caddy. <https://caddyserver.com/docs/caddyfile/directives/log>
  - Respalda: configurar registros de acceso, su salida y formato. La salida por defecto es stderr, y el formato por defecto es JSON cuando stderr no se detecta como terminal.

- **[PROM-VISION]** "Overview". Prometheus. <https://prometheus.io/docs/introduction/overview/>
  - Respalda: registrar series temporales numéricas, incluidas las de arquitecturas orientadas a servicios.
  - Matiz: no es adecuado si se necesita exactitud total, por ejemplo para facturar por petición.

- **[PROM-INSTRUMENTACION]** "Instrumentation". Prometheus. <https://prometheus.io/docs/practices/instrumentation/>
  - Respalda: buenas prácticas de instrumentación, como usar etiquetas en lugar de generar nombres de métricas.

- **[PROM-NOMBRES]** "Metric and label naming". Prometheus. <https://prometheus.io/docs/practices/naming/>
  - Respalda: convenciones de nombres y unidades base.
  - Matiz: cada combinación de etiquetas crea una serie; no uses identificadores de usuario, correos ni valores sin límite.

## 24. Marcos generales de AWS

- **[AWS-WA]** "AWS Well-Architected Framework". AWS. <https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html>
  - Respalda: un marco para entender los compromisos de las decisiones y revisar arquitecturas en AWS. La revisión es una conversación, no una auditoría.

- **[AWS-WA-FIABILIDAD]** "Reliability". AWS Well-Architected Framework. <https://docs.aws.amazon.com/wellarchitected/latest/framework/reliability.html>
  - Respalda: el alcance y las áreas del pilar de fiabilidad.

- **[AWS-PATRONES]** "Cloud design patterns, architectures, and implementations". AWS Prescriptive Guidance. <https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/introduction.html>
  - Respalda: la guía de patrones de modernización con servicios de AWS de la que forman parte varias entradas anteriores.

## 25. Decisiones propias del proyecto

En lo revisado no se encontró (ni se pretende que exista) una referencia pública que respalde por sí sola estos puntos. Márcalos como "decisión propia del proyecto" y cita las fuentes solo como apoyo parcial. La búsqueda no fue exhaustiva.

| Identificador | Decisión propia | Apoyo parcial |
| --- | --- | --- |
| [DP-ESQUEMA] | Una instancia compartida, con esquema, usuario y permisos por servicio, y una tabla de historial de Flyway por esquema. Documenta el riesgo compartido de fallo y capacidad, y el criterio para separar bases. | [MS-DBPS], [PG-ESQUEMAS], [FLYWAY-MULTIESQUEMA], [AWS-WA-ACOPLAMIENTO] |
| [DP-PROMOCION] | Construir una imagen una sola vez desde el tronco y promover el mismo digest entre ambientes, cambiando solo configuración. | [TBD-INTRO], [FOWLER-PIPELINE], [12F-BUILD], [DOCKER-DIGEST], [ECR-INMUTABLE], [GH-AMBIENTES] |
| [DP-REQUEST-ID] | Nombre, formato, generación y política de confianza de `X-Request-Id`, y su relación con `trace-id`. No hay estándar. | [REQID-HEROKU], [REQID-ENVOY], [REQID-CADDY], [W3C-TRACE] |
| [DP-TRAZA-MENSAJES] | Cómo viajan `traceparent` y el identificador de petición por outbox, SNS y SQS (por ejemplo, como atributos). No se verificó una especificación para este trayecto. Con raw delivery, respeta el límite de 10 atributos. | [W3C-TRACE], [OTEL-PROPAGACION], [SNS-RAW] |
| [DP-UID] | Tomar el `uid` de `preferred_username` en `alb-oidc`, contra el consejo de Authelia, porque en este proyecto un `uid` no se renombra ni se reutiliza. Si eso deja de cumplirse, hay que guardar la relación entre `sub` y `uid`. | [AUTHELIA-CLAIMS] |
| [DP-IDENTIDAD] | Un adaptador que unifique la identidad local (cabeceras `Remote-*`, sin firma descrita en las fuentes) y la de AWS (JWT en `x-amzn-oidc-data`), activando cada modo solo en su ambiente y rechazando el otro. | [AUTHELIA-TRUSTED-HEADER], [AWS-ALB-AUTH], [AUTHELIA-CLAIMS], [GOF-ADAPTER] |
| [DP-AUTHELIA-ALB] | Usar Authelia como proveedor OIDC del ALB. No se verificó una guía de esta integración y no se puede probar sin AWS; valídala con una prueba temprana cuando haya cuenta. | [AWS-ALB-AUTH], [AUTHELIA-OIDC], [AUTHELIA-CLAIMS] |
| [DP-S3-LOCAL] | SeaweedFS como sustituto local de S3, con pruebas de compatibilidad del flujo prefirmado. | [SEAWEED-S3], [S3-PREFIRMADAS] |
| [DP-FACTORY] | Si lo que implementas es una "fábrica simple", decláralo así y no como patrón GoF. | [GOF-FACTORIES] |

## 26. Docker, Compose, SSH y la imagen de Postgres

- **[DOCKER-COMPOSE-INCLUDE]** "Use include to modularize Compose files". Docker Docs. <https://docs.docker.com/reference/compose-file/include/>
  - Respalda: `include` suma otra aplicación de Compose. Cada ruta se carga como un modelo propio, con su carpeta de proyecto para resolver rutas relativas, y sus recursos se copian al modelo actual. Se aplica de forma recursiva.
  - Matiz: si dos recursos se llaman igual, Compose muestra un aviso y no intenta combinarlos.

- **[DOCKER-COMPOSE-PERFILES]** "Using profiles with Compose". Docker Docs. <https://docs.docker.com/compose/how-tos/profiles/>
  - Respalda: los servicios sin `profiles` siempre están activos y los que tienen perfil solo arrancan cuando alguno de sus perfiles está activo.

- **[DOCKER-COMPOSE-ARRANQUE]** "Control startup and shutdown order in Compose". Docker Docs. <https://docs.docker.com/compose/how-tos/startup-order/>
  - Respalda: al arrancar, Compose no espera a que un contenedor esté listo, solo a que corra. Para esperar, una dependencia puede pedir `service_healthy`, que se apoya en el `healthcheck`.

- **[DOCKER-COMPOSE-UP]** "docker compose up". Docker Docs. <https://docs.docker.com/reference/cli/docker/compose/up/>
  - Respalda: `--detach` deja los contenedores en segundo plano y `--wait` termina cuando los servicios corren o están sanos. Si cambió la configuración o la imagen de un servicio, detiene y recrea su contenedor conservando los volúmenes montados.

- **[DOCKER-COMPOSE-DOWN]** "docker compose down". Docker Docs. <https://docs.docker.com/reference/cli/docker/compose/down/>
  - Respalda: por defecto quita los contenedores de los servicios y las redes del proyecto. Con `-v` quita además los volúmenes con nombre declarados y los anónimos unidos a los contenedores. Las redes y los volúmenes externos nunca se borran.

- **[DOCKER-COMPOSE-SECRETOS]** "Secrets", referencia de Compose. Docker Docs. <https://docs.docker.com/reference/compose-file/secrets/>
  - Respalda: un secreto puede salir de un archivo o de una variable de entorno del equipo.
  - Matiz: el origen `environment` solo lo admite Docker Compose, no `docker stack deploy`.

- **[DOCKER-CONTEXTOS]** "Docker contexts". Docker Docs. <https://docs.docker.com/engine/manage-resources/contexts/>
  - Respalda: un mismo cliente puede administrar varios motores; cada contexto guarda lo necesario para operar uno de ellos.

- **[DOCKER-BIND-MOUNTS]** "Bind mounts". Docker Docs. <https://docs.docker.com/engine/storage/bind-mounts/>
  - Respalda: un bind mount se crea en el equipo donde corre el motor de Docker, no en el del cliente, y por defecto el contenedor puede escribir en esos archivos. Con un motor remoto no sirve para llegar a archivos del cliente.
  - Matiz: la página no desaconseja los bind mounts en general; describe cuándo tienen limitaciones y riesgos.

- **[DOCKER-PUERTOS]** "Port publishing and mapping". Docker Docs. <https://docs.docker.com/engine/network/port-publishing/>
  - Respalda: publicar un puerto es inseguro por defecto; al incluir `127.0.0.1` o `::1` solo el equipo de Docker llega a él.
  - Matiz: antes de la versión 28.0.0, otros equipos del mismo segmento de red de enlace podían alcanzar puertos publicados en localhost.

- **[DOCKER-RECURSOS]** "Resource constraints". Docker Docs. <https://docs.docker.com/engine/containers/resource_constraints/>
  - Respalda: por defecto un contenedor no tiene límites de recursos; `--memory` fija el máximo de memoria que puede usar.

- **[DOCKER-MULTISTAGE]** "Multi-stage builds". Docker Docs. <https://docs.docker.com/build/building/multi-stage/>
  - Respalda: un Dockerfile puede tener varias etapas y con `--target` se elige en cuál terminar.
  - Matiz: el constructor anterior a BuildKit procesa todas las etapas hasta la elegida, aunque no dependa de ellas.

- **[DOCKER-SYSLOG]** "Syslog logging driver". Docker Docs. <https://docs.docker.com/engine/logging/drivers/syslog/>
  - Respalda: el controlador `syslog` envía los registros a un servidor externo y `syslog-address` admite UDP y TCP, entre otros.

- **[DOCKER-ENTREGA-LOGS]** "Configure logging drivers", modo de entrega. Docker Docs. <https://docs.docker.com/engine/logging/configure/#configure-the-delivery-mode-of-log-messages-from-container-to-log-driver>
  - Respalda: la entrega bloquea por defecto; con `non-blocking` pasa por un búfer en memoria por contenedor, cuyo tamaño fija `max-buffer-size`.
  - Matiz: con el búfer lleno, los mensajes nuevos no se encolan y se pierden.

- **[DOCKER-SEGURIDAD]** "Docker Engine security". Docker Docs. <https://docs.docker.com/engine/security/>
  - Respalda: solo usuarios de confianza deberían controlar el motor de Docker, porque quien lo controla puede, por ejemplo, montar la raíz del equipo en un contenedor y modificarla.
  - Matiz: por defecto el motor corre como root y la página menciona el modo rootless como alternativa.

- **[OPENSSH-SSH]** "ssh(1)", opción `-L`. Páginas del manual de OpenBSD. <https://man.openbsd.org/ssh.1#L>
  - Respalda: `-L` reenvía las conexiones a un puerto local, por el canal cifrado, hacia un destino visto desde el equipo remoto, y se puede fijar la dirección local de escucha. La misma página describe `-N`, para no ejecutar un comando remoto.
  - Matiz: sin dirección explícita, la escucha local depende del ajuste `GatewayPorts`.

- **[PG-IMAGEN]** "postgres", documentación de la imagen oficial, scripts de arranque. Docker Official Images. <https://github.com/docker-library/docs/blob/master/postgres/README.md#initialization-scripts>
  - Respalda: los scripts de `/docker-entrypoint-initdb.d` solo corren si el directorio de datos está vacío; una base existente no se toca al arrancar.
  - Matiz: si un script falla y el contenedor se reinicia con los datos ya iniciados, los scripts no se retoman.

## 27. Patrones del Azure Architecture Center

Como [AZURE-SIDECAR], son fuentes de Microsoft con ejemplos sobre sus servicios. Citarlas no implica que usemos Azure.

- **[AZURE-GATEKEEPER]** "Gatekeeper pattern". Microsoft, Azure Architecture Center. <https://learn.microsoft.com/en-us/azure/architecture/patterns/gatekeeper>
  - Respalda: separar lo expuesto al público de lo que procesa y accede a datos, con una capa que valida y sanea las peticiones antes de pasarlas a destinos internos.
  - Matiz: pide que el guardián corra con privilegios limitados, en la práctica en cómputo separado y con el backend privado, sin lógica de la aplicación ni acceso a sus datos. Advierte latencia añadida y un posible punto único de fallo, y que puede no convenir si el propio backend ya cubre la seguridad y la validación.

- **[AZURE-IDENTIDAD-FEDERADA]** "Federated Identity pattern". Microsoft, Azure Architecture Center. <https://learn.microsoft.com/en-us/azure/architecture/patterns/federated-identity>
  - Respalda: separar la autenticación del código de las aplicaciones y delegarla en un proveedor de identidad de confianza, que emite tokens con claims con los que ellas autorizan.
  - Matiz: dice que puede no convenir cuando hay un solo proveedor de identidad y no hace falta autenticar con ningún otro. También advierte que la autenticación puede ser un punto único de fallo.

- **[AZURE-HEALTH-ENDPOINT]** "Health Endpoint Monitoring pattern". Microsoft, Azure Architecture Center. <https://learn.microsoft.com/en-us/azure/architecture/patterns/health-endpoint-monitoring>
  - Respalda: una herramienta consulta a intervalos un endpoint de la aplicación y evalúa su respuesta. Distingue comprobaciones superficiales, para saber si el proceso responde, de profundas, que incluyen dependencias.
  - Matiz: las comprobaciones profundas consumen recursos y pueden provocar fallos en cascada; los endpoints deben protegerse; y no sustituyen a los registros ni a las métricas.

## Obras mencionadas sin verificar

Estas obras no se consultaron. No tienen identificador y no deben citarse como leídas.

- El texto del libro de Gamma, Helm, Johnson y Vlissides. Solo se verificó su página editorial [GOF-LIBRO].
- El texto de "Building Microservices" y de "Monolith to Microservices". Solo se verificaron sus páginas oficiales.
- El libro "Patterns of Enterprise Application Architecture". Solo se verificaron las dos páginas del catálogo.
- "Release It!", de Michael Nygard, mencionado por [FOWLER-CIRCUIT-BREAKER] y [AWS-CIRCUIT-BREAKER].
- "Continuous Delivery", de Jez Humble y David Farley, mencionado en [TBD-CD].

## Tabla de temas e identificadores

| Tema | Identificadores |
| --- | --- |
| Microservicios | [MS-PATRON], [MS-ARTICULO], [MS-COMPROMISOS], [MS-NEWMAN] |
| Razones en contra de microservicios | [MS-MONOLITO-PRIMERO], [MS-PRIMA], [MS-ENVIDIA], [MS-NEWMAN-MIGRACION]; réplica: [MS-CONTRA-MONOLITO] |
| API Gateway | [MS-GATEWAY], [AWS-RUTEO] |
| Gateway como objeto de acceso externo | [FOWLER-GATEWAY] |
| Backend for Frontend | [BFF-NEWMAN], [BFF-RADAR], [BFF-SOUNDCLOUD], [MS-GATEWAY] |
| Catálogo GoF | [GOF-LIBRO] |
| Facade | [GOF-FACADE] |
| Repository | [POEAA-REPOSITORY] |
| Unit of Work | [POEAA-UOW] |
| Strategy | [GOF-STRATEGY] |
| State | [GOF-STATE] |
| Observer | [GOF-OBSERVER] |
| Publish-Subscribe | [AWS-PUBSUB], [MS-MENSAJERIA], [SNS-FANOUT] |
| Adapter | [GOF-ADAPTER], [AWS-HEXAGONAL] |
| Template Method | [GOF-TEMPLATE] |
| Builder | [GOF-BUILDER] |
| Factory | [GOF-FACTORIES], [GOF-FACTORY-METHOD], [GOF-ABSTRACT-FACTORY], [DP-FACTORY] |
| Saga por coreografía | [MS-SAGA], [AWS-SAGA-COREOGRAFIA] |
| Circuit Breaker | [MS-CIRCUIT-BREAKER], [FOWLER-CIRCUIT-BREAKER], [AWS-CIRCUIT-BREAKER] |
| Retry y resiliencia | [AWS-RETRY], [AWS-WA-REINTENTOS], [AWS-BUILDERS-TIMEOUTS], [AWS-WA-DEGRADACION] |
| Transactional Outbox | [MS-OUTBOX], [AWS-OUTBOX], [MS-POLLING] |
| Idempotent Consumer | [MS-CONSUMIDOR-IDEMPOTENTE], [SQS-AL-MENOS-UNA], [AWS-WA-IDEMPOTENCIA], [FOWLER-RECEPTOR-IDEMPOTENTE] |
| Database per Service y esquema por servicio | [MS-DBPS], [AWS-DBPS], [AWS-BD-COMPARTIDA], [AWS-WA-ACOPLAMIENTO], [PG-ESQUEMAS], [DP-ESQUEMA] |
| Flyway | [FLYWAY-MIGRACIONES], [FLYWAY-HISTORIAL], [FLYWAY-ESQUEMA], [FLYWAY-MULTIESQUEMA], [FLYWAY-UNDO] |
| Strangler Fig | [FOWLER-STRANGLER], [AWS-STRANGLER], [MS-STRANGLER] |
| Sidecar | [MS-SIDECAR], [AZURE-SIDECAR] |
| Dead Letter Queue | [SQS-DLQ], [SNS-DLQ] |
| Mensajería con colas | [MS-MENSAJERIA], [FOWLER-EVENTOS], [AWS-WA-ACOPLAMIENTO], [SQS-ESTANDAR], [SQS-VISIBILIDAD], [ELASTICMQ-REPO] |
| SNS con fan-out, filtros y raw delivery | [SNS-FANOUT], [SNS-FILTRADO], [SNS-ALCANCE], [SNS-POLITICAS], [SNS-RAW] |
| ALB con authenticate-oidc y cabeceras x-amzn-oidc | [AWS-ALB-AUTH], [OIDC-CORE], [AUTHELIA-OIDC], [AUTHELIA-CLAIMS], [DP-AUTHELIA-ALB], [DP-UID] |
| Forward auth con Caddy y Authelia | [CADDY-FORWARD-AUTH], [AUTHELIA-CADDY], [AUTHELIA-AUTHZ], [AUTHELIA-TRUSTED-HEADER], [AUTHELIA-FORWARDED], [AUTHELIA-VALIDACION], [CADDY-REVERSE-PROXY], [CADDY-REQUEST-HEADER], [CADDY-CVE-COPIA], [CADDY-CVE-FASTCGI], [CADDY-AVISO-CONEXION], [CADDY-AVISOS], [CADDY-OPCIONES], [CADDY-HTTPS-LOCAL], [AUTHELIA-ACCESO], [AUTHELIA-POLITICAS], [DP-IDENTIDAD] |
| lldap | [LLDAP-REPO], [AUTHELIA-LLDAP] |
| REST y métodos HTTP | [REST-FIELDING], [IETF-RFC9110], [IETF-RFC5789] |
| Prefijo X- y nombres de cabeceras | [IETF-RFC6648], [HTTP-NOMBRES], [IANA-CAMPOS] |
| X-Request-Id | [REQID-HEROKU], [REQID-ENVOY], [REQID-CADDY], [DP-REQUEST-ID] |
| traceparent y trazas | [W3C-TRACE], [W3C-TRACE-2], [OTEL-PROPAGACION], [MS-TRAZADO], [DP-TRAZA-MENSAJES] |
| Errores HTTP | [IETF-RFC9457] |
| Llaves de idempotencia | [IETF-IDEMPOTENCIA], [AWS-WA-IDEMPOTENCIA], [AWS-BUILDERS-IDEMPOTENCIA] |
| Trunk-based development | [TBD-INTRO], [TBD-RAMAS-CORTAS], [TBD-RELEASE], [TBD-ERRORES], [TBD-CD], [FOWLER-RAMAS] |
| Promoción de imágenes entre ambientes | [FOWLER-PIPELINE], [12F-BUILD], [DOCKER-DIGEST], [ECR-INMUTABLE], [DP-PROMOCION] |
| GitHub y CI/CD | [GH-AMBIENTES], [GH-AMBIENTES-REGLAS], [GH-AMBIENTES-GESTION], [GH-RULESETS], [GH-OIDC-AWS], [GH-DOCKER], [GH-REUSABLES] |
| Conventional Commits | [CC-ES] |
| Módulos Terraform | [TF-ESTRUCTURA], [TF-COMPOSICION], [TF-ESTILO], [TF-WORKSPACES], [TFAWS-ORG], [TFAWS-SQS], [TFAWS-SNS], [TFAWS-ALB], [TF-TEMPLATEFILE] |
| C4 | [C4-INICIO], [C4-DIAGRAMAS] |
| ADR | [ADR-NYGARD], [ADR-FOWLER], [ADR-AWS], [ADR-RADAR], [ADR-ORG] |
| Escenarios de atributos de calidad | [SEI-QAW], [SEI-ATRIBUTOS], [SEI-RAZONAMIENTO] |
| URL prefirmadas de S3 y SeaweedFS | [S3-PREFIRMADAS], [S3-CARGA], [SEAWEED-REPO], [SEAWEED-S3], [SEAWEED-CLI], [MINIO-REPO], [DP-S3-LOCAL] |
| Logs hacia Loki | [MS-LOGS], [LOKI-VISION], [LOKI-ETIQUETAS], [LOKI-METADATOS], [LOKI-ALLOY], [LOKI-PROMTAIL], [ALLOY-INICIO], [ALLOY-DOCKER], [CADDY-LOG] |
| Grafana y Prometheus | [GRAFANA-PROVISION], [GRAFANA-LOKI], [PROM-VISION], [PROM-INSTRUMENTACION], [PROM-NOMBRES] |
| AWS Well-Architected y Prescriptive Guidance | [AWS-WA], [AWS-WA-FIABILIDAD], [AWS-PATRONES] |
| Docker y Compose | [DOCKER-COMPOSE-INCLUDE], [DOCKER-COMPOSE-PERFILES], [DOCKER-COMPOSE-ARRANQUE], [DOCKER-COMPOSE-UP], [DOCKER-COMPOSE-DOWN], [DOCKER-COMPOSE-SECRETOS] |
| Motor de Docker, imágenes y registros | [DOCKER-CONTEXTOS], [DOCKER-BIND-MOUNTS], [DOCKER-PUERTOS], [DOCKER-RECURSOS], [DOCKER-MULTISTAGE], [DOCKER-SYSLOG], [DOCKER-ENTREGA-LOGS], [DOCKER-SEGURIDAD], [PG-IMAGEN] |
| Acceso por SSH | [OPENSSH-SSH] |
| Patrones de borde, identidad y salud | [AZURE-GATEKEEPER], [AZURE-IDENTIDAD-FEDERADA], [AZURE-HEALTH-ENDPOINT] |
