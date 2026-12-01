---
diataxis: tutorial
verificado: 2026-12-01
---

# Primeros pasos

Al terminar tendrás la raíz clonada y sus pruebas en verde.

## Qué necesitas

- Git, Python 3 y acceso a los repos de Techo en GitHub, que son privados. El submódulo de la marca es la excepción.
- Docker en la misma máquina que el código, con memoria suficiente. Para casos distintos, ver [[Docker-Remoto]].

No necesitas instalar JDK ni Node: esas construcciones van dentro de los Dockerfile.

## Pasos

1. Clona la raíz con sus submódulos: `git clone --recurse-submodules https://github.com/Juferoga/techo.git`.
2. Entra a la carpeta: `cd techo`.
3. Corre las pruebas de la raíz: `python3 -B -m unittest discover -s tests -t .`.

## Qué viene después

Lee [[Mapa-del-Sistema]] para ubicar cada repo y [[Ramas-y-Commits]] antes de tu primer cambio.

Por ahora el único submódulo registrado es el de la marca, así que el clon no trae los demás repos. Cada uno debe estar en la ruta que indica [repos.md](../../contratos/repos.md) antes de levantar el stack con [[techo-dev]]. Eso incluye las funciones y la infraestructura.
