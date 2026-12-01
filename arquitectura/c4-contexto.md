# C4: contexto

Techo es un portal para administrar arriendos cerca de las sedes de la Universidad Distrital.

Proyecto académico, no es un canal oficial de la Universidad Distrital.

```mermaid
flowchart TB
    pAdmin(["Administración<br/>[Persona]"])
    pOwner(["Propietario<br/>[Persona]"])
    pTenant(["Inquilino<br/>[Persona]"])
    pTechnician(["Técnico de mantenimiento<br/>[Persona]"])

    techo["Techo<br/>[Sistema]<br/>Propiedades, contratos, cobros y mantenimiento"]

    telegram["Telegram<br/>[Sistema externo]<br/>Falso por defecto"]
    mail["Correo<br/>[Sistema externo]<br/>Mailpit en local, Amazon SES en AWS"]

    pAdmin -->|"Administra usuarios, propiedades y contratos"| techo
    pOwner -->|"Usa el portal según su rol"| techo
    pTenant -->|"Consulta su saldo, paga y pide arreglos"| techo
    pTechnician -->|"Atiende y cierra solicitudes"| techo
    pTenant -->|"Chatea con el bot"| telegram
    techo <-->|"Recibe mensajes y envía avisos"| telegram
    techo -->|"Envía avisos por SMTP"| mail

    classDef person fill:#ffffff,stroke:#000000,color:#000000
    classDef internal fill:#000000,stroke:#000000,color:#ffffff
    classDef external fill:#eeeeee,stroke:#666666,color:#000000
    class pAdmin,pOwner,pTenant,pTechnician person
    class techo internal
    class telegram,mail external
```

## Personas

Los usuarios viven en lldap, cada uno en uno de estos grupos: `admins`, `propietarios`, `inquilinos` y `tecnicos`.

En el portal, cada quien ve lo suyo: el inquilino consulta, paga, pide arreglos y cancela los propios; el propietario consulta sus contratos, cuentas, recibos y solicitudes; el técnico atiende las que tiene asignadas. La consola admite solo al grupo `admins`. El detalle está en [http.md](../contratos/http.md).

## Sistemas externos

| Sistema | Para qué | En local |
| --- | --- | --- |
| Telegram | consultas, avisos y solicitudes con fotos | modo falso mientras `TELEGRAM_TOKEN` esté vacío; contra Telegram de verdad no se ha probado |
| Correo | avisos | Mailpit recibe todo y nada sale a internet; Amazon SES no se ha probado |

No hay pasarela de pagos: los pagos son simulados. Los recordatorios de pago los publica la función `reminders`: en local solo salen cuando alguien llama a `POST /invoke`, y en AWS los dispararía una regla diaria de EventBridge que no se ha probado.

## Notación

Se sigue el modelo C4: [C4-INICIO](https://c4model.com/) define sus niveles y es independiente de la notación, y [C4-DIAGRAMAS](https://c4model.com/diagrams) enumera sus diagramas. El dibujo con `flowchart` de Mermaid es decisión propia del proyecto.
