---
diataxis: explanation
verificado: 2026-12-01
---

# Mapa del sistema

Techo separa el portal y la administración en APIs propias que se apoyan en tres servicios de dominio.

Lo que sigue está construido y corre en local, salvo `infra/`, que solo se valida. Nada está desplegado.

## Capas

| Carpeta | Repos | Papel |
| --- | --- | --- |
| `apps/` | web, admin | portal y consola de administración |
| `services/` | portal-api, admin-api | una API por tipo de interfaz |
| `services/` | contracts, payments, maintenance | dominio, cada uno con su esquema |
| `integrations/` | bot, notifications | Telegram y correo, cada uno con su esquema |
| `functions/` | reminders, receipts | recordatorios y recibos en PDF, sin base; en local son servidores HTTP |
| `data/` | db | migraciones de todos los esquemas |
| `infra/` | infra, monitoring | Terraform que nunca se aplica y OpenAPI de las APIs de entrada |
| `libs/` | java-commons | código común de Java |
| `tools/` | dev | el stack local |
| `ci/` | ci | los workflows reutilizables |

## Cómo se hablan

La entrada autentica a la persona. Las APIs toman la identidad de una sola fuente según `IDENTITY_PROVIDER`: las cabeceras de la entrada en local o el token firmado del ALB en AWS. Con ella consultan a los servicios por REST y propagan `traceparent` y `X-Request-Id`.

Lo que puede esperar viaja como evento por colas. La entrega puede repetirse o llegar desordenada, así que cada consumidor descarta duplicados.

El pago, el recibo y el aviso se coordinan con eventos, sin un orquestador central. La saga termina en local: `payments` pide el recibo, `receipts` guarda el PDF y responde, `payments` lo marca `READY` y `notifications` avisa. Sin `receipts`, el recibo se queda en `REQUESTED`. `reminders` publica sus recordatorios cuando alguien lo invoca; en AWS lo dispararía EventBridge.

## Dónde profundizar

- [Diagrama de contexto](../../arquitectura/c4-contexto.md)
- [Diagrama de contenedores](../../arquitectura/c4-contenedores.md)
- [Diagramas de componentes](../../arquitectura/c4/README.md)
- [Patrones](../../PATRONES.md)
- [Decisiones de arquitectura](../../arquitectura/adr/README.md)
- [Infraestructura](../../arquitectura/infraestructura.md)
- [Atributos de calidad](../../arquitectura/calidad/atributos-de-calidad.md)
- [[Contratos-Transversales]]
