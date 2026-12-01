# ADR 0002: Authelia como proveedor de identidad

Estado: aceptada el 2026-12-01.

Verificación: probado solo en local con `smoke` de `techo-dev`, que entra con los usuarios de juguete, registra un TOTP con el correo en Mailpit, exige el grupo `admins` y pasa por los clientes `alb-portal` y `alb-admin` sin ningún ALB. Sin probar: AWS y el inicio de sesión desde un navegador real.

## Contexto

Hay cuatro roles. El portal pide un factor y la consola de administración pide dos, con TOTP. Se necesita una pantalla para gestionar usuarios, un entorno que corra completo en local y que las aplicaciones no guarden contraseñas.

## Decisión

Usamos Authelia para el login, el segundo factor, OIDC y el forward auth. Los usuarios y grupos viven en lldap, que trae interfaz web. La base DN es `dc=techo,dc=local` y los grupos son `admins`, `propietarios`, `inquilinos` y `tecnicos`. El identificador de usuario en todo el sistema es el `uid` de lldap.

El portal pide un factor a cualquier usuario autenticado. La consola de administración admite solo al grupo `admins` y con dos factores (TOTP); los demás reciben 403. El correo de registro del segundo factor llega a Mailpit y `admin-api` vuelve a comprobar el grupo.

En local el cliente OIDC es `grafana`. Como referencia para AWS quedan dos clientes: `alb-portal`, con un factor, y `alb-admin`, con dos factores y solo para el grupo `admins`.

El comando `init` de `techo-dev` genera los secretos de Authelia y la llave RSA del emisor en archivos que Git ignora.

## Alternativas

| Alternativa | A favor | Por qué no |
| --- | --- | --- |
| Keycloak | proveedor de identidad muy completo, con consola propia | pesa más y trae mucha configuración que no usaríamos |
| Amazon Cognito | administrado e integrado con el balanceador | el proyecto no tiene credenciales de AWS y quiere correr completo en local |
| Servicio externo de identidad | casi sin operación | depende de una cuenta de terceros y de internet |
| Login propio | control total | guardar contraseñas, segundo factor y sesiones es un riesgo que no queremos asumir |

La comparación es una valoración del proyecto: las características de las alternativas no se contrastaron con fuentes.

## Consecuencias

A favor:

- Una sola identidad sirve al portal, la consola y Grafana.
- Al arrancar se crea un usuario de juguete por rol, con correo bajo `@techo.test` y la contraseña de `DEMO_USER_PASSWORD`.

Costos:

- Authelia ofrece su rol de proveedor OpenID Connect como beta abierta, aunque declara estar certificado. Su comportamiento puede cambiar entre versiones.
- Son dos piezas que operar, Authelia y lldap, con sus secretos y la llave del emisor OIDC.
- lldap aclara que no es un servidor LDAP completo y que algunos servicios no son compatibles.
- La configuración vive en archivos y va dentro de la imagen o en secretos, porque no hay bind mounts.
- `admin-api` gestiona usuarios por la API GraphQL de lldap y queda atada a esa herramienta.
- El `sub` que emite Authelia es un UUID opaco y no el `uid`. En AWS el `uid` se toma de `preferred_username`, como explica el [ADR 0005](0005-forward-auth-local-alb-oidc-y-adaptador-de-identidad.md).
- La regla de administración se declara en Authelia y se repite en `admin-api`: son dos sitios que mantener de acuerdo.
- En local hay que convivir con certificados y dominios `techo.localhost`.
- En AWS, Authelia y lldap corren como servicios en ECS. El subdominio de Authelia no lleva acción de autenticación y lldap no se publica. Su disponibilidad es un problema por resolver.
- Si Authelia cae, nadie entra a las interfaces.

## Referencias

- Decisión propia del proyecto: elegir Authelia y lldap, los factores por interfaz, los clientes OIDC y su alojamiento en ECS.
- [AUTHELIA-OIDC](https://www.authelia.com/configuration/identity-providers/openid-connect/provider/). Authelia puede ser proveedor OpenID Connect y no relying party. Matiz: ese rol figura como beta abierta.
- [AUTHELIA-CLAIMS](https://www.authelia.com/integration/openid-connect/openid-connect-1.0-claims/). `sub` es un UUID v4; el nombre de usuario viaja en `preferred_username` y los grupos en `groups`, por UserInfo según el alcance pedido.
- [AUTHELIA-ACCESO](https://www.authelia.com/configuration/security/access-control/#rule-matching-concept-2-subject-criteria-requires-authentication). Las reglas se evalúan en orden y manda la primera que coincide; las que filtran por persona o grupo exigen autenticarse.
- [AUTHELIA-POLITICAS](https://www.authelia.com/configuration/identity-providers/openid-connect/provider/#authorization_policies). Permite políticas propias por cliente OIDC. Matiz: recomienda en general que el control por roles lo haga la aplicación, y por eso `admin-api` vuelve a comprobar el grupo.
- [AUTHELIA-LLDAP](https://www.authelia.com/integration/ldap/lldap/). Authelia documenta la integración con lldap. Matiz: la guía pide adaptar los valores de muestra.
- [LLDAP-REPO](https://github.com/lldap/lldap). Servidor ligero de usuarios con interfaz web y API GraphQL. Matiz: no es un servidor LDAP completo.
