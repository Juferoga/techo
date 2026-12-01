# Atributos de calidad

Cada escenario es un objetivo de diseño. Ninguna medida se ha tomado todavía y no se debe citar como resultado.

Las medidas suponen el stack local con datos de demostración, salvo que el ambiente diga otra cosa. Habrá que ajustarlas cuando existan pruebas que las midan.

Las seis partes de cada escenario siguen a [SEI-QAW](https://www.sei.cmu.edu/library/quality-attribute-workshops-qaws-third-edition/) ([informe en PDF](https://www.sei.cmu.edu/documents/716/2003_005_001_14249.pdf)). Matiz: ese informe las usa en un taller con interesados que además prioriza los escenarios y los relaciona con metas de negocio. Ese taller no se ha hecho: los escenarios y sus cifras son decisión propia del proyecto.

| Escenario | Atributo |
| --- | --- |
| [SEG-1](#seg-1) | Seguridad: identidad falsificada |
| [SEG-2](#seg-2) | Seguridad: rutas internas del bot |
| [SEG-3](#seg-3) | Seguridad: identidad en el modo de AWS |
| [REN-1](#ren-1) | Rendimiento: inicio del portal |
| [DIS-1](#dis-1) | Disponibilidad: pago sin generador de recibos |
| [CON-1](#con-1) | Confiabilidad: evento duplicado |
| [CON-2](#con-2) | Confiabilidad: broker caído |
| [CON-3](#con-3) | Confiabilidad: mensaje que siempre falla |
| [MOD-1](#mod-1) | Modificabilidad: consumidor nuevo en la nube |
| [OBS-1](#obs-1) | Observabilidad: seguir una petición |
| [PRO-1](#pro-1) | Capacidad de despliegue: promover la misma imagen |
| [PRU-1](#pru-1) | Capacidad de prueba: pruebas sin instalar SDK |
| [POR-1](#por-1) | Portabilidad: levantar en otra máquina |

## SEG-1

Seguridad: identidad falsificada.

| Parte | Descripción |
| --- | --- |
| Fuente | una persona con sesión válida de inquilino |
| Estímulo | envía `Remote-User`, `Remote-Groups` y `X-Api-Key` falsos |
| Ambiente | local, a través de la entrada |
| Artefacto | Caddy y las APIs con `gateway-headers` |
| Respuesta | la entrada borra lo que llegó y pone la identidad que confirma Authelia |
| Medida objetivo | en el 100 % de las peticiones probadas llega a la API la identidad real y ninguna cabecera falsa |

## SEG-2

Seguridad: rutas internas del bot.

| Parte | Descripción |
| --- | --- |
| Fuente | cualquier persona desde el navegador |
| Estímulo | pide una ruta bajo `/api/bot/` |
| Ambiente | local, a través de la entrada |
| Artefacto | Caddy |
| Respuesta | responde sin reenviar a `portal-api` |
| Medida objetivo | el 100 % de las peticiones recibe 404 y `portal-api` no registra ninguna |

## SEG-3

Seguridad: identidad en el modo de AWS.

| Parte | Descripción |
| --- | --- |
| Fuente | quien alcance una API sin pasar por una autenticación válida |
| Estímulo | envía `Remote-User` falso con un `x-amzn-oidc-data` ausente, con firma inválida, de otro `signer`, `iss` o `client`, o vencido |
| Ambiente | pruebas del adaptador con `alb-oidc` y llaves propias; no prueba un ALB real |
| Artefacto | el adaptador de identidad de las dos APIs |
| Respuesta | rechaza la petición y nunca usa las cabeceras `Remote-*` |
| Medida objetivo | se rechaza el 100 % de los casos y en cero de ellos la identidad sale de `Remote-*` |

## REN-1

Rendimiento: inicio del portal.

| Parte | Descripción |
| --- | --- |
| Fuente | 20 inquilinos al mismo tiempo |
| Estímulo | abren su página de inicio |
| Ambiente | stack completo en una máquina con memoria suficiente, ya caliente |
| Artefacto | `portal-api` y los servicios que consulta |
| Respuesta | devuelve `/home` con los datos del inquilino |
| Medida objetivo | p95 menor de 800 ms y menos del 1 % de errores durante 5 minutos |

## DIS-1

Disponibilidad: pago sin generador de recibos.

| Parte | Descripción |
| --- | --- |
| Fuente | un inquilino |
| Estímulo | registra un pago simulado |
| Ambiente | `receipts` detenido |
| Artefacto | `payments` y la cola de solicitudes de recibo |
| Respuesta | registra el pago, deja el recibo solicitado y lo completa al volver `receipts` |
| Medida objetivo | el 100 % de los pagos se registra y el recibo queda listo antes de 2 minutos desde que `receipts` vuelve |

## CON-1

Confiabilidad: evento duplicado.

| Parte | Descripción |
| --- | --- |
| Fuente | la cola `techo-receipt-results` o la de notificaciones |
| Estímulo | entrega dos veces el mismo evento con igual `eventId` |
| Ambiente | operación normal |
| Artefacto | `payments` y `notifications`, cada uno con su tabla `processed_events` |
| Respuesta | aplica el efecto una sola vez y confirma ambas entregas |
| Medida objetivo | en 100 eventos duplicados no hay cambios ni correos repetidos, ni un segundo `receipt.ready` |

## CON-2

Confiabilidad: broker caído.

| Parte | Descripción |
| --- | --- |
| Fuente | un servicio productor con outbox |
| Estímulo | guarda un cambio que genera un evento |
| Ambiente | colas no disponibles durante 5 minutos |
| Artefacto | outbox y relevo |
| Respuesta | conserva el evento y lo publica cuando las colas vuelven |
| Medida objetivo | cero eventos perdidos y publicación completa antes de 2 minutos desde la recuperación |

## CON-3

Confiabilidad: mensaje que siempre falla.

| Parte | Descripción |
| --- | --- |
| Fuente | un productor |
| Estímulo | envía un mensaje que el consumidor no puede procesar |
| Ambiente | operación normal |
| Artefacto | cola y su DLQ |
| Respuesta | aparta el mensaje y sigue con los demás |
| Medida objetivo | tras 5 recepciones está en la DLQ y los mensajes válidos se siguen procesando |

## MOD-1

Modificabilidad: consumidor nuevo en la nube.

| Parte | Descripción |
| --- | --- |
| Fuente | una persona que desarrolla |
| Estímulo | necesita que otra cola reciba un evento existente |
| Ambiente | diseño de AWS, donde un cambio de filtro puede tardar hasta 15 minutos |
| Artefacto | tema, suscripciones e infraestructura |
| Respuesta | agrega la cola y su suscripción filtrada, y la ruta local equivalente |
| Medida objetivo | cero cambios de código en los productores |

## OBS-1

Observabilidad: seguir una petición.

| Parte | Descripción |
| --- | --- |
| Fuente | quien opera el sistema |
| Estímulo | recibe un reporte de error con su `requestId` |
| Ambiente | stack local con logs centralizados |
| Artefacto | logs de APIs y servicios |
| Respuesta | reconstruye el recorrido de la petición con una sola búsqueda |
| Medida objetivo | el 100 % de los servicios que participaron aparece con el mismo `X-Request-Id` en menos de 5 minutos de trabajo |

## PRO-1

Capacidad de despliegue: promover la misma imagen.

| Parte | Descripción |
| --- | --- |
| Fuente | quien publica una versión |
| Estímulo | marca un commit de `main` con `dev-v1.0.0` y después con `staging-v1.0.0` y `v1.0.0` |
| Ambiente | diseño de promoción, que todavía no está implementado |
| Artefacto | la imagen construida en `main` y los despliegues |
| Respuesta | despliega en cada ambiente esa imagen y solo cambia la configuración |
| Medida objetivo | el mismo digest en los tres ambientes y cero reconstrucciones para desplegar |

## PRU-1

Capacidad de prueba: pruebas sin instalar SDK.

| Parte | Descripción |
| --- | --- |
| Fuente | una persona que desarrolla o el pipeline |
| Estímulo | construye la etapa `test` de un repo |
| Ambiente | máquina con Docker y sin JDK ni Node |
| Artefacto | el Dockerfile del repo |
| Respuesta | corre las pruebas y detiene la construcción si fallan |
| Medida objetivo | el 100 % de los repos con Dockerfile cumple y ninguno pide instalar un SDK |

## POR-1

Portabilidad: levantar en otra máquina.

| Parte | Descripción |
| --- | --- |
| Fuente | una persona nueva en el proyecto |
| Estímulo | clona el workspace y levanta el stack |
| Ambiente | una máquina limpia con Docker y memoria suficiente |
| Artefacto | `techo-dev` |
| Respuesta | levanta la infraestructura y los servicios sin editar código |
| Medida objetivo | todos los servicios sanos en menos de 30 minutos, descargas y construcciones incluidas |
