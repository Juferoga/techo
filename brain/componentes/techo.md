---
diataxis: reference
verificado: 2026-12-01
---

# techo

El repo raíz une el workspace y guarda lo que no pertenece a un solo repo. No tiene servicio ni puerto.

## Contenido

| Ruta | Qué es |
| --- | --- |
| `brain/` | estas notas, incluidas las de cada repo |
| `arquitectura/` | diagramas C4, decisiones, infraestructura, calidad y referencias |
| `contratos/` | acuerdos entre repos |
| `PATRONES.md` | cada patrón, su estado y dónde está |
| `.ud-manual-marca/` | submódulo del manual de marca |
| `tests/` | validaciones de las notas, la documentación y los archivos del repo |
| `LICENSE` | GPL-2.0-only; las exclusiones están en el README |

## Flujo

Trunk, como todos los repos. Ver [[Ramas-y-Commits]].

## Pruebas

Usan `unittest` de la biblioteca estándar. Dos grupos miran las carpetas de los demás repos: las rutas citadas y los diagramas de componentes. Si una carpeta no está, como en el CI y en la etapa `test` de Docker, se omiten. Ver [[Pruebas]].

## Integración continua

Llama a `python.yml` de [[techo-ci]] sin construir imagen de ejecución, porque no hay nada que desplegar. No se ha ejecutado en GitHub.

## Archivos ignorados

`.gitignore` solo nombra lo que produce el proyecto, las carpetas de los demás repos y los archivos comunes de sistema y editor; lo personal de cada máquina va en su gitignore global. `.dockerignore` es una lista blanca: si la etapa `test` necesita un archivo nuevo, hay que agregarlo.

## Submódulos

Solo la marca está registrada. Los demás repos irán como submódulos con URL relativa `../<repo>.git`; sus carpetas están en `.gitignore`, así que registrar uno por primera vez necesita `git submodule add -f`.

## Límites conocidos

- Las pruebas comprueban que rutas y nombres existan, no que la explicación sea correcta.
- Hay una nota por cada repo de [la tabla de repos](../../contratos/repos.md); la de cada uno resume su README y su código, y se revisa a mano.
- Los repos todavía no son submódulos: se leen desde su carpeta.
