# ADR 0001: microservicios

Estado: aceptada el 2026-12-01.

Verificación: probado solo en local: las APIs, los servicios, las integraciones y los fronts construidos levantan juntos con `techo-dev`, y su `smoke` los recorre por HTTP. Las funciones `reminders` y `receipts` corren en ese mismo Compose, y `smoke` comprueba que el recibo llega a `READY` y que el recordatorio llega por correo. Los repos todavía no están registrados como submódulos. Sin probar: AWS, GitHub y un navegador real.

## Contexto

Techo cubre propiedades, contratos, cobros, pagos y mantenimiento. Es un proyecto de Arquitectura de Software y Patrones de Diseño, y además sirve para practicar y mostrar el trabajo en un workspace de muchos repos.

Por el tamaño del producto y de sus usuarios no hace falta repartirlo. La razón principal para hacerlo es de aprendizaje y de demostración, y conviene decirlo. Varias de las fuentes consultadas desaconsejan partir así.

## Decisión

Separamos el sistema en servicios de dominio (`contracts`, `payments`, `maintenance`), una API para cada interfaz (`portal-api`, `admin-api`), adaptadores (`bot`, `notifications`) y funciones (`reminders`, `receipts`). Cada pieza va en su repo. La raíz las reúne con submódulos.

## Alternativas

| Alternativa | A favor | Por qué no |
| --- | --- | --- |
| Monolito modular | una sola entrega, transacciones locales y mucha menos operación | no permite practicar la comunicación entre servicios ni mostrar trabajo multirepo |
| Monolito con un proceso en segundo plano | resuelve los recibos y avisos sin repartir el dominio | deja fuera los mismos objetivos |
| Todo en funciones | poca administración de servidores | complica el entorno local y esconde los patrones de los servicios |
| Microservicios en un solo repo | cambios atómicos entre piezas | queremos practicar ramas, PR y pipelines por repo |

Para un producto real de este tamaño, empezaríamos por el monolito modular.

## Consecuencias

A favor:

- Cada dominio tiene límites visibles, su propio esquema y su propio ciclo.
- Se pueden usar y comparar varios stacks.

Costos:

- Una función que toca front, API e infraestructura exige PR en varios repos y un orden de integración.
- Desaparecen las transacciones entre dominios: hay consistencia eventual, mensajes duplicados y compensaciones.
- Depurar una petición obliga a seguirla por varios procesos con `traceparent` y `X-Request-Id`, como explica el [ADR 0010](0010-cabeceras-y-errores-http.md).
- Los contratos hay que mantenerlos a mano y se pueden desalinear.
- Se repiten Dockerfile, pipeline y configuración en cada repo.
- El stack completo pide bastante memoria en la máquina de trabajo ([ADR 0008](0008-computo-en-una-sola-maquina.md)).
- Varios stacks multiplican las versiones que hay que mantener.
- Las fuentes del estilo piden que cada servicio sea dueño de su base. Compartimos instancia y separamos por esquema, que es la forma más débil de esa separación ([ADR 0004](0004-esquema-por-servicio.md)).

Opción de evolución: si más adelante hubiera que reemplazar poco a poco un sistema existente, se podría usar el patrón Strangler en la entrada, desviando rutas una por una. Es un patrón de migración y Techo se construye desde cero, así que no está implementado y esta decisión no depende de él.

## Referencias

- Decisión propia del proyecto: la razón (aprender y demostrar) y el reparto concreto en servicios, APIs, adaptadores y funciones.
- [MS-PATRON](https://microservices.io/patterns/microservices.html). Define el estilo como dos o más servicios desplegables por separado y débilmente acoplados, con fuerzas a favor de separar y de agrupar.
- [MS-ARTICULO](https://martinfowler.com/articles/microservices.html). Describe el estilo, incluida la gestión descentralizada de datos.
- [MS-MONOLITO-PRIMERO](https://martinfowler.com/bliki/MonolithFirst.html). Desaconseja nuestro camino: según lo que ha observado su autor, los casos de éxito suelen partir de un monolito que creció, y construir microservicios desde cero suele acabar en problemas. El mismo autor aclara que la postura no es unánime.
- [MS-PRIMA](https://martinfowler.com/bliki/MicroservicePremium.html). Desaconseja nuestro camino: recomienda no considerar microservicios salvo que el sistema sea demasiado complejo para un monolito. Techo no lo es.
- [MS-ENVIDIA](https://www.thoughtworks.com/radar/techniques/microservice-envy). Advierte contra adoptarlos por moda y recuerda la complejidad operativa que añaden. La propia página indica que no está en la edición actual del Radar.
- [MS-CONTRA-MONOLITO](https://martinfowler.com/articles/dont-start-monolith.html). Da el argumento contrario: si la meta ya es una arquitectura de microservicios, su autor sostiene que empezar por un monolito suele ser un error.
- [FOWLER-STRANGLER](https://martinfowler.com/bliki/StranglerFigApplication.html), [AWS-STRANGLER](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/strangler-fig.html) y [MS-STRANGLER](https://microservices.io/patterns/refactoring/strangler-application.html). Tratan la sustitución gradual de un sistema heredado. AWS exige además tener su código. No aplican hoy a Techo.
