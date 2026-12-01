---
diataxis: reference
verificado: 2026-12-01
---

# techo-ci

Workflows reutilizables de GitHub Actions que llaman los demás repos. No tiene servicio ni puerto.

Ruta `ci/techo-ci`, categoría `pipeline`, flujo trunk.

## Workflows

| Workflow | Para |
| --- | --- |
| `java.yml` | Spring Boot, Quarkus y la librería Java |
| `node.yml` | NestJS, Express, React y funciones Node |
| `angular.yml` | Angular |
| `python.yml` | Python, funciones Python y los repos `techo`, `techo-db` y `techo-dev` |
| `terraform.yml` | Terraform: formato, inicio sin backend y validación |

Los cuatro de aplicación delegan en `application.yml`, que construye la etapa `test` y después la imagen final. Se llaman con `uses: Juferoga/techo-ci/.github/workflows/<stack>.yml@main`; las entradas están en [ci.md](../../contratos/ci.md) y en su README.

## Cómo se prueba

`docker build --target test -t techo-ci:test .`: actionlint, shellcheck, los scripts y una simulación de los workflows.

## Límites conocidos

- Ningún workflow se ha ejecutado en GitHub: la simulación no lo reemplaza.
- Con repos privados hay dos pasos manuales: dar acceso a Actions y crear `CONTEXTS_TOKEN` para los contextos privados.
- No publica, no promueve y no despliega imágenes; un tag solo verifica ([ADR 0009](../../arquitectura/adr/0009-flujo-trunk-y-promocion-de-la-misma-imagen.md)).
- Los repos lo llaman con `@main` y las acciones de terceros van por etiqueta, no por SHA.
- La sintaxis de sus acciones propias pide un runner reciente y no sirve en GitHub Enterprise Server.
