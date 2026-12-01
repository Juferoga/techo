# ADR 0008: el código y Docker en una sola máquina

Estado: aceptada el 2026-12-01.

Verificación: el stack local sin bind mounts se comprueba con `smoke` de `techo-dev`. El camino opcional con un contexto de Docker remoto no tiene una prueba de integración contra un motor remoto.

## Contexto

Construir los proyectos de Java y Node y levantar el stack completo pide bastante memoria. Separar el código de Docker obliga a enviar contextos por la red y a cuidar dos lugares con estado.

## Decisión

El código y Docker viven en la misma máquina de trabajo, que debe tener memoria suficiente. Las construcciones ocurren dentro de Dockerfile multi-stage, sin instalar JDK ni Node, y se turnan para limitar cuántas corren a la vez según la carga de la máquina. `techo-dev` construye sus imágenes de a una.

El stack no usa bind mounts, tampoco para el socket de Docker: todo entra en las imágenes o por variables y secretos de Compose. Los puertos se publican en `127.0.0.1`. Quien use el navegador desde otra máquina los alcanza por un túnel SSH que conserva los mismos números.

Un contexto de Docker remoto sigue siendo posible porque no hay bind mounts. Se configura con `TECHO_DOCKER_CONTEXT` y `TECHO_SSH_HOST`, que vienen vacíos.

Solo se toca el proyecto de Compose `techo` y las imágenes que empiezan por `techo`.

## Alternativas

| Alternativa | A favor | Por qué no |
| --- | --- | --- |
| El código en una máquina y Docker en otra | la máquina donde se edita puede ser modesta | duplica el lugar de trabajo, envía contextos por la red y depende de que ambas estén disponibles |
| Levantar solo una parte del stack | menos recursos | no sirve para probar los flujos completos |
| Entorno de desarrollo en la nube | disponible desde cualquier lado | tiene costo y depende de un proveedor |

## Consecuencias

A favor:

- Hay una sola copia de trabajo y las construcciones no esperan a que viaje el contexto.
- Las mismas imágenes sirven con Docker local o remoto.

Costos:

- La máquina es un punto único: sin acceso a ella no hay código ni stack, y lo que no esté respaldado en otro lugar se puede perder.
- La memoria y las construcciones se disputan en la misma máquina, de ahí que las construcciones se turnen.
- Sin bind mounts, cada cambio obliga a reconstruir la imagen y el ciclo es más lento.
- Para usar el navegador desde otra máquina hay que mantener el acceso por SSH y el túnel.
- Quien controla Docker tiene un control muy amplio sobre la máquina.
- Si se comparte, hay que evitar `prune` y no tocar recursos ajenos.
- Lo que se ejecute fuera de Docker necesita sus dependencias en esa misma máquina; las pruebas pesadas se lanzan construyendo la etapa `test`.

## Referencias

- Decisión propia del proyecto: poner el código y Docker en la misma máquina, no usar bind mounts y turnar las construcciones. Ninguna fuente pública consultada recomienda esta forma de trabajo. Las siguientes solo respaldan hechos puntuales en los que se apoya.
- [DOCKER-BIND-MOUNTS](https://docs.docker.com/engine/storage/bind-mounts/). Un bind mount se crea en el equipo del motor y no en el del cliente, así que con un motor remoto no llega a los archivos de quien lo usa. Matiz: no desaconseja los bind mounts en general.
- [DOCKER-MULTISTAGE](https://docs.docker.com/build/building/multi-stage/). Varias etapas en un Dockerfile y elección de la etapa final con `--target`.
- [DOCKER-PUERTOS](https://docs.docker.com/engine/network/port-publishing/). Al publicar en `127.0.0.1` solo el equipo de Docker llega al puerto. Matiz: antes de la versión 28.0.0 podían llegar otros equipos del mismo segmento de red.
- [OPENSSH-SSH](https://man.openbsd.org/ssh.1#L). `ssh -L` reenvía un puerto local hacia un destino visto desde el equipo remoto.
- [DOCKER-CONTEXTOS](https://docs.docker.com/engine/manage-resources/contexts/). Un cliente puede administrar varios motores.
- [DOCKER-SEGURIDAD](https://docs.docker.com/engine/security/). Solo usuarios de confianza deberían controlar el motor, porque con él se puede modificar el equipo.
