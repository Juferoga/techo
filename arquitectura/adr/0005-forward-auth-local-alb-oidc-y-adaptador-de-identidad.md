# ADR 0005: forward auth en local, authenticate-oidc en AWS y adaptador de identidad

Estado: aceptada el 2026-12-01. La parte de AWS es una referencia sin desplegar y no se puede probar sin AWS.

Verificación: en local, `smoke` de `techo-dev` comprueba el forward auth y el borrado de cabeceras por HTTP, sin navegador. `alb-oidc` solo se probó en las dos APIs con llaves y tokens propios. Sin probar: el ALB, su integración con Authelia, CloudFront y un navegador real.

## Contexto

La autenticación debe ocurrir en la entrada para que las aplicaciones no implementen login. En local la entrada es Caddy. En AWS es un ALB. No entregan la identidad igual: Caddy pregunta a Authelia y copia cabeceras `Remote-*`, que viajan sin firma; el ALB hace el flujo OIDC, mantiene su cookie de sesión y entrega los datos de la persona en un JWT firmado, en `x-amzn-oidc-data`.

## Decisión

En local, antes de forward auth Caddy borra del cliente `Remote-*` y `X-Api-Key`. Después copia `Remote-User`, `Remote-Email`, `Remote-Name` y `Remote-Groups` de la respuesta de Authelia. `/api/health`, `/api/metrics` y las rutas `/api/bot/*` responden 404 desde Caddy: el bot llama a `portal-api` por la red interna con `X-Api-Key`.

En AWS, solo como referencia, el ALB usa `authenticate-oidc` contra Authelia con dos reglas y dos clientes: `alb-portal`, de un factor, para el portal, y `alb-admin`, de dos factores y grupo `admins`, para administración. Las dos reglas piden los alcances `openid profile email groups`, porque por defecto el ALB solo pide `openid`.

Las tareas de las APIs solo aceptan tráfico del grupo de seguridad del ALB. `portal-api` acepta además el del bot. El ALB responde 404 a `/api/bot/*`, y esas rutas exigen `X-Api-Key`.

Authelia y lldap corren en ECS; el subdominio de Authelia no lleva acción de autenticación y lldap no se publica. CloudFront reenvía `/api/*` y `/oauth2/*` al ALB por 443 con todas las cabeceras, parámetros y cookies, y sin caché.

Las APIs reciben la identidad por un adaptador que elige la fuente con `IDENTITY_PROVIDER`. Nunca mezclan las dos.

| Valor | Dónde | Regla |
| --- | --- | --- |
| `gateway-headers` | `APP_ENV` `local` o `dev` | confía en `Remote-*`, que solo pone Caddy; con `staging`, `prod` o sin `APP_ENV` la API no arranca |
| `alb-oidc` | AWS | ignora cualquier `Remote-*` que llegue; valida la firma ES256 de `x-amzn-oidc-data`, que `signer` sea el ARN de `ALB_ARN` y que no haya vencido; toma el usuario del token firmado |

Con `alb-oidc`, cada API valida además de la firma:

- que `signer` sea el ARN del ALB;
- que `iss` sea el emisor esperado;
- que `client` sea su propio cliente, `alb-portal` o `alb-admin`: las dos reglas comparten ALB y `signer` no las distingue;
- que no haya vencido, leyendo `exp` donde la documentación de AWS dice que viene.

El `sub` de Authelia es un UUID opaco, así que el `uid` se toma de `preferred_username`. Authelia desaconseja usar ese claim para identificar cuentas. Lo aceptamos como decisión propia porque en este proyecto un `uid` no se renombra ni se reutiliza. Si eso deja de cumplirse, hay que guardar la relación entre `sub` y `uid`.

Dentro de la red interna, las APIs propagan a los servicios `Remote-User`, `Remote-Email`, `Remote-Name` y `Remote-Groups` ya validados. `admin-api` vuelve a comprobar el grupo.

## Alternativas

| Alternativa | A favor | Por qué no |
| --- | --- | --- |
| Cada API hace el flujo OIDC | igual en todos los ambientes | repite sesiones y seguridad en dos stacks de Java |
| Un proxy con forward auth también en AWS | mismo comportamiento que en local | es un componente más que operar delante o detrás del ALB |
| Confiar en `x-amzn-oidc-identity` | no hay que validar un JWT | va sin firma y la aplicación no puede verificarla |
| API Gateway con autorizador | control por ruta | el proyecto no crea un API Gateway en AWS |

## Consecuencias

A favor:

- El dominio de las dos APIs recibe una identidad con la misma forma en ambos ambientes.
- Las aplicaciones no manejan contraseñas.

Costos y riesgos en local:

- Caddy tuvo dos fallos de suplantación de cabeceras con `forward_auth`, corregidos en 2.11.2 y 2.11.4; el segundo requería `php_fastcgi`, que no usamos. Otro aviso, sobre `forward_auth` y `reverse_proxy` juntos, se corrigió en 2.11.5: una petición podía salir por la conexión del otro destino. Fijamos una versión posterior en `versiones.md` y además borramos las cabeceras antes de autenticar.
- Los servicios, y las APIs en local, confían en cabeceras. Authelia recomienda enviarlas por una red de confianza y restringir en la aplicación las redes de origen. En la red de Compose, cualquier contenedor podría falsificarlas.

Costos y riesgos en AWS:

- La integración del ALB con Authelia no se puede probar sin AWS y Authelia declara su proveedor OIDC como beta abierta. De `alb-oidc` solo se podrá probar el adaptador, con llaves y tokens propios.
- El ALB exige que el emisor y sus endpoints se resuelvan en el DNS público y tengan certificado de una autoridad pública.
- Identificar por `preferred_username` va contra la documentación de Authelia, que admite la pareja `iss` y `sub` para vincular cuentas. Si un `uid` se renombrara o se reutilizara, una persona podría quedar con los datos de otra. Nada lo impide automáticamente.
- Esos claims y `groups` salen de UserInfo según los alcances. Falta confirmar con Authelia real que lleguen con los cuatro que pide el ALB.
- El ejemplo de AWS pone `exp`, `iss`, `client` y `signer` en la cabecera del JWT, y la firma usa base64url con relleno. La biblioteca debe aceptar ese relleno y leer ahí el vencimiento.
- Reenviar todo y no usar caché en `/api/*` y `/oauth2/*` renuncia a que CloudFront acelere esas rutas.
- El tráfico del bot llega a `portal-api` sin pasar por la autenticación del ALB: depende del grupo de seguridad y de `X-Api-Key`, una llave compartida que hay que guardar y rotar.
- Por defecto el ALB redirige al proveedor cuando no hay sesión, algo incómodo para las llamadas del front. El contrato pide que `/api/*` responda 401 y que las páginas redirijan, así que en AWS hacen falta dos reglas, una con `deny` y otra con `authenticate`.
- Un `IDENTITY_PROVIDER` equivocado abriría la suplantación. Por eso las dos APIs no arrancan si falta o no es uno de los dos valores, ni con `gateway-headers` fuera de `local` o `dev`. La barrera depende de que `APP_ENV` esté bien puesto.
- En ambos ambientes, lo que se prueba en local no prueba la configuración de AWS.

## Referencias

- [DP-IDENTIDAD](../referencias.md#25-decisiones-propias-del-proyecto). Decisión propia del proyecto: un adaptador con dos modos excluyentes y la propagación de `Remote-*` en la red interna.
- [DP-UID](../referencias.md#25-decisiones-propias-del-proyecto). Decisión propia del proyecto: tomar el `uid` de `preferred_username`.
- Decisión propia del proyecto: el acceso del bot a `portal-api` en AWS y el 404 de `/api/bot/*` en el ALB.
- [DP-AUTHELIA-ALB](../referencias.md#25-decisiones-propias-del-proyecto). Decisión propia del proyecto: usar Authelia como proveedor del ALB; no se verificó una guía de esa integración.
- [CADDY-FORWARD-AUTH](https://caddyserver.com/docs/caddyfile/directives/forward_auth) y [AUTHELIA-CADDY](https://www.authelia.com/integration/proxies/caddy/). La comprobación previa, la copia de cabeceras y la integración con `Remote-*`. Matiz: no hay que confiar en subredes completas que contengan otros servicios.
- [CADDY-REQUEST-HEADER](https://caddyserver.com/docs/caddyfile/directives/request_header). Cómo borrar cabeceras de la petición.
- [CADDY-CVE-COPIA](https://github.com/caddyserver/caddy/security/advisories/GHSA-7r4p-vjf4-gxv4) y [CADDY-CVE-FASTCGI](https://github.com/caddyserver/caddy/security/advisories/GHSA-f59h-q822-g45g). Los dos avisos de suplantación y sus versiones corregidas.
- [CADDY-AVISO-CONEXION](https://github.com/caddyserver/caddy/security/advisories/GHSA-6365-7ppr-5r92). Peticiones enviadas por la conexión equivocada al combinar `forward_auth` y `reverse_proxy`; corregido en 2.11.5.
- [AUTHELIA-TRUSTED-HEADER](https://www.authelia.com/integration/trusted-header-sso/introduction/). Significado de `Remote-*`. Matiz: deben ir por una red de confianza y la aplicación debería restringir los orígenes.
- [AWS-ALB-AUTH](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-authenticate-users.html). La acción OIDC, el alcance por defecto, la validación de `x-amzn-oidc-data`, dónde viene `exp`, las cabeceras sin firma, el grupo de seguridad y las exigencias de DNS, certificados y CloudFront. Matiz: su ejemplo de validación solo exige comprobar firma y `signer`; comprobar `iss` y `client` es decisión del proyecto.
- [AUTHELIA-OIDC](https://www.authelia.com/configuration/identity-providers/openid-connect/provider/). Matiz: el rol de proveedor está en beta abierta.
- [AUTHELIA-CLAIMS](https://www.authelia.com/integration/openid-connect/openid-connect-1.0-claims/). `sub` es un UUID y su documentación desaconseja usar `preferred_username` para identificar cuentas.
- [GOF-ADAPTER](https://refactoring.guru/design-patterns/adapter) y [AWS-HEXAGONAL](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/hexagonal-architecture.html). Apoyan la idea de adaptar interfaces incompatibles y de aislar el dominio de la infraestructura. No hablan de identidad.
