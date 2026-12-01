---
diataxis: how-to
verificado: 2026-12-01
---

# Cómo probar

Cada repo prueba en su etapa `test` de Docker, y los livianos se pueden probar sin ella.

## Repo raíz

- Local: `python3 -B -m unittest discover -s tests -t .`.
- En contenedor: `docker build --target test .`.
- Con los demás repos en su carpeta, la primera comprueba además las rutas citadas y los diagramas de componentes. En el contenedor y en el CI esas pruebas se omiten.

Revisan las notas, la documentación, las citas, la licencia y los archivos ignorados, y que ambientes, ramas, cabeceras y categorías coincidan con los contratos. Que una cita coincida con la bibliografía no prueba que la fuente diga lo que se le atribuye: eso se comprueba abriéndola.

## Los demás repos

Construye la etapa `test` desde la carpeta de cada uno, con los contextos que diga [[Docker-Remoto]]. La construcción falla si fallan las pruebas. [[techo-db]] tiene además una integración que se corre a mano.

## De punta a punta

Con el stack levantado, `tools/techo-dev/bin/techo-stack demo load` y después `tools/techo-dev/bin/techo-stack smoke`. Es lo único que junta las piezas reales, también `receipts` y `reminders`; entra por HTTP, no por un navegador. Sin los datos de `demo load`, el grupo `grafana` falla y dice cómo cargarlos.

## Qué no se ha probado

AWS, GitHub y un navegador real. Los workflows de [[techo-ci]] construyen la misma etapa `test`, pero nunca se han ejecutado en GitHub.
