# Arquitectura de Techo

Esta carpeta describe el diseño acordado en [`contratos/`](../contratos/reglas.md) y lo que ya está construido. Las funciones `reminders` y `receipts` están construidas y corren en `techo-dev`. Los repos `techo-infra` y `techo-monitoring` existen, pero su Terraform solo se valida y no se ha aplicado nada en AWS. Una decisión o una fila de infraestructura no demuestra por sí sola que algo esté implementado: cada ADR dice qué se probó solo en local y qué no se ha probado.

| Documento | Contenido |
| --- | --- |
| [C4 de contexto](c4-contexto.md) | quién usa Techo y con qué sistemas habla |
| [C4 de contenedores](c4-contenedores.md) | aplicaciones, almacenes, colas e identidad |
| [C4 de componentes](c4/README.md) | el interior de las APIs y los servicios construidos |
| [Decisiones](adr/README.md) | por qué se eligió cada cosa y cuánto cuesta |
| [Infraestructura](infraestructura.md) | cada decisión de infraestructura con su respaldo |
| [Atributos de calidad](calidad/atributos-de-calidad.md) | escenarios medibles que se toman como objetivo |
| [Referencias](referencias.md) | bibliografía verificada, con sus matices |
