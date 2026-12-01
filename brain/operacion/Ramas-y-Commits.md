---
diataxis: reference
verificado: 2026-12-01
---

# Ramas y commits

Todos los repos usan trunk y los commits siguen Conventional Commits.

## Ramas

| Rama | Para qué | Sale de | Vuelve a |
| --- | --- | --- | --- |
| `main` | única permanente y protegida | | |
| `feature/<desc>-TECHO-<n>` | una historia | `main` | `main`, por PR |
| `hotfix/<desc>-TECHO-<n>` | un arreglo urgente | `main` | `main`, por PR |

`<n>` es el número de la historia: la historia TECHO-7 puede ir en `feature/saldo-inicial-TECHO-7`. Mantén las ramas pocos días. No hay ramas por ambiente.

Durante la construcción inicial se trabaja en `main`.

## Ambientes y promoción

Los ambientes son `dev`, `staging` y `prod`. La imagen que se construye en `main` se identifica por su commit y se promueve sin reconstruir. Los tags marcan la promoción: `dev-vX.Y.Z`, `staging-vX.Y.Z` y `vX.Y.Z`, que es producción. La CI de un tag solo verifica. La promoción todavía no está implementada. Ver el [ADR 0009](../../arquitectura/adr/0009-flujo-trunk-y-promocion-de-la-misma-imagen.md).

## Sprints

Duran 14 días desde el 2026-11-30 y no aparecen en los nombres de rama.

## Commits

- En español, como `tipo(alcance): descripción`.
- El mensaje lleva solo la autoría de quien hace el cambio.
- Sin emojis.
