# ADR 0009: flujo trunk y promoción de la misma imagen

Estado: aceptada el 2026-12-01. La publicación y la promoción de imágenes no están implementadas.

Verificación: `techo-ci` prueba sus workflows en local con actionlint y una simulación. Sin probar: GitHub. Ningún workflow se ha ejecutado allí y no hay nada publicado ni promovido.

## Contexto

Techo reparte el código en muchos repos. Con una rama por ambiente, cada cambio habría que moverlo por varias ramas en cada repo, y nada aseguraría que lo probado sea lo que llega a producción.

## Decisión

Todos los repos usan trunk.

- La única rama permanente es `main`, protegida. Durante la construcción inicial se trabaja directamente en ella.
- Las ramas cortas son `feature/<desc>-TECHO-<n>` y `hotfix/<desc>-TECHO-<n>`, con PR a `main`. `<n>` es el número de la historia.
- No hay ramas por ambiente. La imagen que se construye en `main` se identifica por su commit y se promueve sin reconstruir.
- Los ambientes son `dev`, `staging` y `prod`. Los tags marcan la promoción: `dev-vX.Y.Z`, `staging-vX.Y.Z` y `vX.Y.Z`, que es producción. La infraestructura y las librerías se versionan igual.
- El CI de cada repo se dispara con `push` a `main`, con esos tags y con todo `pull_request`. El CI de un tag solo verifica: no publica ni despliega, y lo que se despliega es la imagen construida desde `main`.
- Los sprints duran 14 días desde el 2026-11-30 y no aparecen en los nombres de rama. Los commits siguen Conventional Commits en español.

## Alternativas

| Alternativa | A favor | Por qué no |
| --- | --- | --- |
| GitFlow con ramas por ambiente | cada ambiente se ve como una rama | obliga a mezclar entre ramas en cada repo y las ramas pueden divergir |
| Ramas de release | aíslan la estabilización y los parches | con este tamaño preferimos corregir hacia adelante |
| Reconstruir en cada ambiente | cada pipeline es independiente | la imagen de producción no sería la que se probó |
| Commit directo a `main` siempre | el flujo más corto | queremos revisión y CI antes de integrar |

## Consecuencias

A favor:

- Se puede probar y desplegar el mismo binario en todos los ambientes, cambiando solo la configuración.
- No hay ramas que promover ni que mezclar entre ambientes.

Costos y límites:

- Una rama corta debería durar un par de días como mucho y ser de una persona, o dos si programan en pareja. Que el sprint dure 14 días no autoriza ramas de 14 días, y nada lo impide automáticamente. Las funciones que tocan varios repos necesitan cambios pequeños y compatibles.
- Un tag de imagen con el commit no es inmutable por sí mismo: puede volver a apuntar a otro contenido. El digest sí fija el contenido y ECR permite volver inmutables los tags, con exclusiones configurables. Recomendamos registrar y desplegar el digest; el contrato identifica la imagen por su commit.
- Hoy nada publica ni promueve imágenes. Los workflows construyen la etapa `test` y la imagen final, también cuando llega un tag. Esa construcción sirve para validar y su resultado no debe desplegarse: promover es reutilizar la imagen de `main`.
- El nombre de la rama exige la clave de la historia, así que todo cambio en rama necesita una. Hoy nada impide automáticamente otro nombre.
- Un `hotfix/` sale de `main`, así que lleva consigo lo que ya esté allí sin promover. Hay que mantener `main` siempre desplegable; la fuente sobre ramas de release describe la otra salida, crear una tarde desde un tag, que aquí no usamos.
- Como la promoción se marca a mano con tags, esto no es entrega continua con despliegue automático a un ambiente de pruebas.
- Un tag se puede mover o borrar si nadie lo impide.
- La protección de `main` depende del plan de GitHub mientras los repos sean privados: los rulesets en privados piden un plan de pago, igual que configurar ambientes. Con los planes Free, Pro y Team, los revisores obligatorios de un ambiente solo existen en repos públicos. Hasta resolverlo, "protegida" puede ser solo un acuerdo. No se comprobó la configuración de los repos.

## Referencias

- [DP-PROMOCION](../referencias.md#25-decisiones-propias-del-proyecto). Decisión propia del proyecto: construir una vez desde `main`, promover la misma imagen, los tres ambientes, el formato de las ramas y los tags `dev-vX.Y.Z`, `staging-vX.Y.Z` y `vX.Y.Z`. Ninguna fuente describe el flujo completo.
- [TBD-INTRO](https://trunkbaseddevelopment.com/). Una sola rama principal; las ramas cortas sirven para revisión y CI. Matiz: no son para publicar artefactos antes de integrar, y por eso las imágenes salen de `main`.
- [TBD-RAMAS-CORTAS](https://trunkbaseddevelopment.com/short-lived-feature-branches/). Matiz: un par de días como máximo y una persona, o dos en pareja.
- [TBD-ERRORES](https://trunkbaseddevelopment.com/youre-doing-it-wrong/). Ramas compartidas o que duran más de un par de días ya no son este modelo.
- [TBD-RELEASE](https://trunkbaseddevelopment.com/branch-for-release/). Quien hace entrega continua puede prescindir de ramas de release y corregir hacia adelante.
- [TBD-CD](https://trunkbaseddevelopment.com/continuous-delivery/). Describe la entrega continua como redesplegar automáticamente en un ambiente de pruebas; no es lo que hacemos.
- [FOWLER-RAMAS](https://martinfowler.com/articles/branching-patterns.html). Desaconseja las ramas por ambiente como sustituto de la configuración.
- [FOWLER-PIPELINE](https://martinfowler.com/bliki/DeploymentPipeline.html). La primera etapa suele generar los binarios para las siguientes, que pueden pedir aprobación manual.
- [12F-BUILD](https://12factor.net/build-release-run). Separa construcción, release y ejecución; la release combina la construcción con la configuración y es inmutable.
- [DOCKER-DIGEST](https://docs.docker.com/reference/cli/docker/image/pull/) y [ECR-INMUTABLE](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html). El digest fija el contenido; ECR puede impedir sobrescribir tags. Matiz: tiene exclusiones.
- [GH-RULESETS](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), [GH-AMBIENTES-GESTION](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) y [GH-AMBIENTES-REGLAS](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments). Límites de cada plan en repos privados.
- [CC-ES](https://www.conventionalcommits.org/es/v1.0.0/). Formato de los commits.
