---
diataxis: how-to
verificado: 2026-12-01
---

# Acceso y Docker remoto

El código y Docker viven en la misma máquina; usa esto si trabajas desde otra o si decides separar Docker.

## Ver el stack desde otra máquina

1. Comprueba que puedes entrar por SSH sin escribir contraseña.
2. Abre un túnel que conserve los números: `ssh -L 8443:127.0.0.1:8443 <usuario>@<equipo>`.
3. Agrega un `-L` por cada puerto que necesites. La lista está en [puertos.md](../../contratos/puertos.md).

## Docker en otra máquina, opcional

1. Crea el contexto: `docker context create <tu-contexto> --docker host=ssh://<usuario>@<equipo>`.
2. Pruébalo: `docker --context <tu-contexto> info`.
3. En el `.env` de [[techo-dev]] define `TECHO_DOCKER_CONTEXT=<tu-contexto>` y `TECHO_SSH_HOST=<usuario>@<equipo>`.

No hace falta cambiar el contexto por defecto. Funciona porque el stack no usa bind mounts.

## Pruebas pesadas

Desde la carpeta del repo: `docker build --target test .`, con `--context <tu-contexto>` si Docker es remoto.

Si su Dockerfile pide contextos con nombre, agrégalos:

- `--build-context commons=../../libs/techo-java-commons`
- `--build-context brand=../../.ud-manual-marca`

## Cuidado

En una máquina compartida no se limpia con `prune`. No borres volúmenes, imágenes ni contenedores que no sean de Techo.
