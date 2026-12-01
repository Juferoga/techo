---
diataxis: reference
verificado: 2026-12-01
---

# techo-java-commons

Librería Java 21 sin dependencias de producción: cabeceras, trazas, identidad, errores RFC 9457, paginación y sobre de eventos.

Ruta `libs/techo-java-commons`, categoría `library`. No es un servicio y no tiene puerto.

## Quién la usa

[[techo-portal-api]], [[techo-admin-api]], [[techo-contracts]] y [[techo-maintenance]] la reciben como contexto de construcción `commons`. Cada uno escribe sus filtros y adaptadores.

## Cómo se prueba

`docker build --target test .`. Falla si la cobertura baja del 98 % de líneas o del 95 % de ramas, si el compilador avisa algo o si entra una dependencia de producción.

## Límites conocidos

- No se publica en ningún repositorio de Maven: se instala al construir cada imagen. El CI solo la verifica.
- Solo lee y transporta identificadores de traza; no registra operaciones ni tiempos.
- Un `tracestate` de más de 512 caracteres se descarta entero.
- Para exigir que `data` sea un objeto mira el tipo de Java, no el JSON resultante, y no reconoce el `ObjectNode` de Jackson 3.
