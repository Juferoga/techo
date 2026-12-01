---
diataxis: reference
verificado: 2026-12-01
---

# techo-infra

Infraestructura de AWS en Terraform: red, RDS, S3 y CloudFront, SNS y SQS, Secrets Manager, ALB con OIDC, ECS Fargate y Lambdas.

Ruta `infra/techo-infra`, categoría `iac`. Terraform 1.17.2 y proveedor AWS 6.74.0, con los módulos `red`, `base-datos`, `almacenamiento`, `mensajeria`, `secretos`, `balanceador`, `servicio-ecs` y `funciones`, un `.tfvars` por ambiente y los OpenAPI de entrada en `openapi/`.

## Depende de

Los contratos de red, identidad y mensajería y los OpenAPI de [[techo-portal-api]] y [[techo-admin-api]].

## Cómo se corre y se prueba

- Validación: `docker build --target test .` (corre `terraform fmt -check`, `init -backend=false`, `validate` y comprueba los `.tfvars` y los OpenAPI en JSON).

## Límites conocidos

- Nunca se ha ejecutado `terraform plan` ni `terraform apply` contra AWS.
- No define backend remoto de estado ni despliega certificados reales.
- En local no se usa: [[techo-dev]] reemplaza S3, SQS y el ALB con SeaweedFS, ElasticMQ y Caddy.
