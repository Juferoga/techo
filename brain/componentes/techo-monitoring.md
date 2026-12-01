---
diataxis: reference
verificado: 2026-12-01
---

# techo-monitoring

Observabilidad de AWS en Terraform: grupos de registros y filtros en CloudWatch, alarmas sobre SNS y Amazon Managed Grafana.

Ruta `infra/techo-monitoring`, categoría `iac`. Terraform 1.17.2 y proveedor AWS 6.74.0, con los módulos `registros` (incluye los grupos de las funciones `techo-reminders` y `techo-receipts`), `alarmas` y `tableros`, y un `.tfvars` por ambiente.

## Depende de

Los nombres de recursos producidos por [[techo-infra]] (clúster ECS, servicios, ALB, RDS, DLQ de SQS y Lambdas).

## Cómo se corre y se prueba

- Validación: `docker build --target test .` (corre `terraform fmt -check`, `init -backend=false` y `validate`).

## Límites conocidos

- Nunca se ha ejecutado `terraform plan` ni `terraform apply` contra AWS.
- En local lo reemplazan Loki, Prometheus y Grafana de [[techo-dev]], con otras fuentes: los tableros de negocio de local consultan Postgres.
- La versión de Amazon Managed Grafana y las métricas de negocio en CloudWatch no se han probado contra una cuenta real.
