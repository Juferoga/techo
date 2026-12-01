# ADR 0011: interés de mora por tramos entre abonos

Estado: aceptada el 2026-12-01.

Verificación: probado solo en local. `payments` lo prueba con dobles, sin SQL real. `smoke` de `techo-dev` comprueba que una cuenta vencida entra en mora, pero no el valor del interés. La regla no se ha contrastado con normas sobre intereses ni con tasas reales.

## Contexto

Una cuenta vencida admite abonos y el interés se recalcula cada vez que se evalúa la mora. Si se calculara el saldo del momento por todos los días de atraso, un abono tardío rebajaría el interés que ya se había causado, y el resultado dependería de cuándo se evalúa.

## Decisión

El interés se calcula por tramos, desde el vencimiento hasta la fecha de evaluación:

- cada tramo entre abonos usa el saldo de canon que había en él, y la fecha de cada abono es la de Bogotá;
- los abonos cubren primero el canon, y solo el canon causa interés;
- se suma saldo por días de todos los tramos, se multiplica por `monthlyRate` (0.02 es 2 %) entre 30 y se redondea al peso una sola vez;
- la tasa es la vigente en la fecha de evaluación y sin tasa no hay interés;
- va en un único ítem `LATE_INTEREST` que se reemplaza en cada evaluación y nunca queda por debajo de lo que ya se abonó a ese interés.

La regla es la de [http.md](../../contratos/http.md). En `techo-payments`, los tramos salen de `services/techo-payments/src/late-fees/arrears-periods.ts` y la aritmética, con enteros, está en `services/techo-payments/src/late-fees/late-fee-strategy.ts`.

## Alternativas

| Alternativa | A favor | Por qué no |
| --- | --- | --- |
| Saldo actual por todos los días de atraso | un cálculo muy simple | un abono reduce el interés ya causado |
| Guardar lo causado en cada abono o evaluación | no hay que recorrer los abonos otra vez | agrega estado que mantener y el redondeo se repite en cada paso |
| Causar el interés a diario con una tarea | el valor siempre está al día | pide una tarea programada y más registros |
| Interés compuesto | refleja el costo del dinero en el tiempo | es más difícil de explicar y de comprobar, y no lo necesita el proyecto |

La comparación es una valoración del proyecto.

## Consecuencias

A favor:

- Un abono nunca rebaja el interés de los tramos anteriores.
- Repetir la evaluación con la misma fecha, los mismos abonos y la misma tasa da el mismo valor.
- Redondear una sola vez evita acumular diferencias entre tramos.

Costos y límites:

- Cada evaluación lee los abonos de cada cuenta abierta y recorre sus tramos.
- La tasa vigente se aplica a todos los tramos: cambiarla cambia el interés de los días anteriores, salvo el piso de lo ya abonado.
- La mora solo se evalúa cuando alguien llama a `POST /invoices/overdue-evaluation`; no hay tarea programada.
- Una cuenta pagada no se vuelve a evaluar. Quien paga todo el saldo no paga los días posteriores a la última evaluación, y si no hubo ninguna, no paga interés.
- Las migraciones no insertan tasas: hasta que alguien registre una, no hay interés.

## Referencias

- Decisión propia del proyecto: los tramos, la base sobre el canon, el mes de 30 días, el redondeo único, la tasa vigente a la fecha de evaluación y el piso de lo ya abonado.
