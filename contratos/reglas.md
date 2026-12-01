# Reglas comunes

Aplican a todos los repos de Techo.

## Contenido publicable

- Los repos de GitHub son privados hoy, pero se escriben como si fueran a abrirse. Nada de secretos, llaves privadas, correos personales, rutas absolutas de una máquina ni nombres de equipos.
- El proyecto es propio: sus nombres, textos, plantillas y carpetas salen de este diseño o de fuentes públicas citadas, también en pruebas, ejemplos y mensajes de commit.
- Todos los datos son falsos. Ningún nombre, cédula ni dirección real.

## Git

- Flujo trunk (ver `repos.md`). Durante la construcción inicial se trabaja en `main`.
- Conventional Commits en español. El mensaje lleva solo la autoría de quien hace el cambio.
- Cada persona usa su propia configuración de Git.
- Publicar es un paso aparte, que pasa por una revisión antes de subir los cambios.

## Licencia

- Cada repo trae `LICENSE` con el texto completo de la GNU GPL versión 2 (SPDX `GPL-2.0-only`) y una sección "Licencia" en el README.
- Lo que no es nuestro queda excluido y se dice en el README, como en ud-manual-marca: el material de la Universidad Distrital (escudo y marca U. Distrital, incluido el kit calcado) se rige por las normas de la Universidad; las fuentes Montserrat y Lato siguen con la SIL Open Font License.
- Toda imagen que copie las fuentes copia también sus archivos `OFL-*.txt`.

## Archivos ignorados

- `.gitignore` solo nombra lo que produce el propio proyecto y los archivos de sistema o editor comunes. Nada de carpetas de herramientas personales: eso va en el gitignore global de cada máquina.
- `.dockerignore` es una lista blanca: `*` y después una línea `!` por cada entrada necesaria.

## Código

- Sin comentarios de ningún tipo en ningún archivo, incluidos YAML, Dockerfile, SQL, shell y Terraform. La única excepción es la primera línea `#!` de un script. `# syntax=` tampoco se usa.
- Se explica con nombres. El código va en inglés; la interfaz, los README y los mensajes, en español.
- Cada cosa va en la carpeta de su dominio y las pruebas son espejo de `src`.
- Las pruebas pasan, comprueban comportamiento y no se repiten. La suite corre en menos de 30 segundos, sin contar la construcción, y apunta a 80 % de cobertura en lo nuevo.
- Ninguna URL `http://localhost:<puerto>` como valor por defecto en código productivo: las URL llegan por variables de entorno.

## Textos

- Español, tuteando.
- Sin emojis, sin flechas ni viñetas Unicode, sin raya larga, sin puntos suspensivos Unicode y sin símbolos de chulo.
- README corto: qué es, cómo se corre y cómo se prueba.

## Cómputo

- El código y Docker están en el mismo equipo. Los repos no nombran equipos ni llevan rutas absolutas.
- Las construcciones de imágenes pasan por un turno que limita cuántas corren a la vez según la carga de la máquina.
- Sin bind mounts, incluido el socket de Docker. La configuración va dentro de la imagen o por variables y secretos de Compose, para que funcione también con Docker remoto.
- Solo se toca lo del proyecto de Compose `techo` y las imágenes que empiecen por `techo`. Prohibido `prune` y borrar volúmenes, imágenes o contenedores ajenos.
- Los puertos se publican en `127.0.0.1`.
- Las imágenes llevan versión exacta de `versiones.md`. Nunca `latest`.

## Referencias

- Cada ADR, cada fila de `PATRONES.md` y cada decisión de infraestructura cita una fuente de `techo/arquitectura/referencias.md` con su identificador y su enlace, o dice "Decisión propia del proyecto".
- Una fuente solo se cita para lo que de verdad dice: ábrela y compruébalo. Si matiza o desaconseja lo que hacemos, se dice.

## Dockerfile

- Multi-stage, con una etapa `test` que ejecuta las pruebas (`docker build --target test`) y falla si ellas fallan.
- La última etapa es la de ejecución, con usuario sin privilegios cuando la imagen base lo permita.
- Para generar archivos que se versionan (lockfiles, Maven wrapper) usa una etapa dedicada y `--output type=local,dest=<carpeta>`.
- Contextos adicionales con nombre: `commons` (la librería Java) y `brand` (la marca).

## Definición de terminado

| Entregable | apps, services, integrations | functions | data | infra, libs, ci, tools, raíz |
| --- | --- | --- | --- | --- |
| README, `.gitignore`, `.env.example`, `PATRONES.md` | sí | sí | sí | sí |
| Dockerfile multi-stage | sí | sí | sí | solo si construye algo |
| `GET /health` | sí | sí, en el servidor local | no | no |
| Pruebas | unitarias | unitarias | validación de migraciones | validaciones |
| CI que llama a `techo-ci` | sí | sí | sí | sí |
| OpenAPI en `openapi/openapi.yaml` | si expone HTTP | si expone HTTP fuera del local | no | no |

`PATRONES.md` es una tabla con patrón, dónde está (archivo y clase o sección) y por qué. Solo patrones que existan de verdad; si el repo no aplica ninguno, lo dice.

La nota del brain de cada repo vive en `techo/brain/` y la escribe quien trabaja en el repo raíz.
