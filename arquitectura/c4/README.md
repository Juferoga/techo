# C4: componentes

Estos diagramas muestran por dentro las APIs y los servicios construidos, con los nombres de sus clases.

| Documento | Contenedor |
| --- | --- |
| [portal-api](portal-api.md) | API del portal y del bot |
| [admin-api](admin-api.md) | API de la consola |
| [contracts](contracts.md) | edificios, unidades y contratos |
| [payments](payments.md) | cobros, pagos, mora y recibos |
| [maintenance](maintenance.md) | solicitudes de mantenimiento |

No hay diagrama de componentes de las funciones `reminders` y `receipts`: aparecen como contenedores en la vista de [contenedores](../c4-contenedores.md) y su relación con `payments` está en [payments](payments.md). Los fronts, `bot` y `notifications` solo aparecen en la vista de [contenedores](../c4-contenedores.md).

## Cómo leerlos

| Dibujo | Significado |
| --- | --- |
| rectángulo | clases, interfaces o funciones del repo; la primera línea son sus nombres reales |
| hexágono | un tipo que viene de otra librería |
| cilindro, caja doble y óvalo | base de datos, cola y sistema externo |
| flecha continua | usa |
| flecha punteada | implementa la interfaz |
| flecha gruesa | las conecta el arranque o una clase de configuración |

No son un inventario completo: dejan fuera los tipos de datos, los filtros de búsqueda y la traducción de errores cuando no explican la estructura. Una prueba de la raíz comprueba, cuando las carpetas de los repos están presentes, que cada nombre existe y que cada flecha entre rectángulos tiene una referencia en el código. No comprueba que no falten flechas.

El dibujo con `flowchart` de Mermaid es decisión propia del proyecto; los niveles son los de [C4-DIAGRAMAS](https://c4model.com/diagrams).
