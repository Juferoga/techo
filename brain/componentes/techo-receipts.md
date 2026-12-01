---
diataxis: reference
verificado: 2026-12-01
---

# techo-receipts

Función Lambda en Node con Serverless Framework que genera recibos de pago en PDF y los sube a S3.

Ruta `functions/techo-receipts`, categoría `lambda`, puerto local 8402.

## Depende de

La cola `techo-receipt-requests`, S3 para guardar `receipts/{paymentId}.pdf` y `techo-receipt-results` (o SNS en AWS) para avisar a [[techo-payments]].

## Cómo se corre y se prueba

- Con el stack: [[techo-dev]], perfil `integrations`; `smoke` comprueba que el recibo de cada pago llega a `READY` y que su PDF queda en S3.
- Imagen: `docker build -t techo/receipts:dev .`
- Pruebas: `docker build --target test .`

## Límites conocidos

- En local corre como servidor HTTP (`/health` y `/metrics`) y consume la cola; su métrica `techo_receipts_processed_total` se ve en el tablero de salud de Grafana.
- Con SNS y como Lambda solo se probó con dobles: no se ha desplegado con Serverless Framework en AWS.
- Genera PDF 1.4 propio sin tipografías embebidas ni despliegue real con Serverless Framework en AWS.
