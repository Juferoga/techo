---
diataxis: reference
verificado: 2026-12-01
---

# Índice del brain de Techo

Este índice reúne las notas del workspace por dominio.

Proyecto académico, no es un canal oficial de la Universidad Distrital.

## Inicio

- [[Primeros-pasos]]: de cero a tener el workspace listo.
- [[Identidad-Visual]]: la marca y el aviso que llevan los fronts.

## Arquitectura

- [[Mapa-del-Sistema]]: qué piezas hay y cómo se hablan.
- [[Contratos-Transversales]]: dónde está cada acuerdo entre repos.

## Componentes

Hay una nota por cada uno de los 18 repos construidos.

- [[techo]]: el repo raíz.
- [[techo-web]]: el portal.
- [[techo-admin]]: la consola de administración.
- [[techo-portal-api]]: la API del portal y del bot.
- [[techo-admin-api]]: la API de la consola.
- [[techo-contracts]]: propiedades y contratos.
- [[techo-payments]]: cobros, pagos, mora y recibos.
- [[techo-maintenance]]: solicitudes de mantenimiento.
- [[techo-bot]]: Telegram.
- [[techo-notifications]]: correo y avisos.
- [[techo-reminders]]: recordatorios diarios de pago.
- [[techo-receipts]]: recibos de pago en PDF.
- [[techo-db]]: las migraciones.
- [[techo-infra]]: infraestructura en Terraform y OpenAPI de entrada.
- [[techo-monitoring]]: monitoreo y alarmas en Terraform.
- [[techo-java-commons]]: la librería Java común.
- [[techo-dev]]: el entorno local.
- [[techo-ci]]: los workflows reutilizables.

## Operación

- [[Docker-Remoto]]: construir y levantar en otro equipo.
- [[Pruebas]]: qué se prueba dónde.
- [[Ramas-y-Commits]]: flujos, ramas y mensajes.

## Historias

- [[Como-Escribir-Historias]]: formato y lugar de las historias.
- Ejemplos: [[techo-1]], [[techo-2]], [[techo-3]], [[techo-4]], [[techo-5]], [[techo-6]].

## Regla de las notas

Cada nota declara `diataxis` y `verificado`. La fecha dice cuándo se revisó contra su fuente: los contratos o el código. Revisar no es ejecutar.

## Qué se ha probado

Lo construido se ha probado solo en local: las pruebas de cada repo, casi siempre con dobles, y `smoke` de [[techo-dev]] contra el stack. No se ha probado en AWS, en GitHub ni en un navegador real.
