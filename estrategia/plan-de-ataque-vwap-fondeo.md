# Plan de ataque — Estrategia VWAP: cuenta real, escalado y fondeo hasta 10.000

**Meta de Ruben (2026-12-15):** sacar dinero de la cuenta real con la estrategia VWAP, ir subiendo lotaje con cabeza, exportar beneficio a cuentas de fondeo y replicar varias hasta acumular un montón de 10.000. Sin nada bárbaro, con cabeza: «no hay tiempo, pero tampoco pausa».

**Esto no es asesoramiento financiero ni una promesa de beneficio.** Es un plan de proceso con criterios medibles de paso entre fases. Ninguna fase se salta por corazonada: se pasa cuando los números lo dicen, y se retrocede cuando los números lo dicen.

## Hechos de partida (verificados 2026-12-15)

- Registro de cruces VWAP spot: **1.286 cruces** entre el 13 y el 15 de diciembre de 2026, 16 instrumentos, velas M1 de cTrader, alertas cada 15 minutos.
- Calidad A por nivel: **banda +1,00: 43,7 % · banda −1,00: 44,0 % · cruce de VWAP: 10,0 %** (sobre cruces juzgados A/B/C).
- GBP/JPY: 43,8 % de calidad A, el instrumento más fiable del registro corto.
- Herramientas ya montadas: alertas spot cada 15 min con registro automático, **VWAP Lab** para analizar el registro, **journal** en GitHub para el diario, diario de operaciones por voz con post-mortem los domingos.
- Contexto: sensible al coste. El capital de trading **no** compite con deudas ni con el colchón de vida.

## Inferencias e hipótesis (a validar, no hechos)

- [HIPÓTESIS] Los cruces de banda tienen ventaja operable; los cruces de VWAP central son ruido (10 % A) y quedan fuera de la estrategia hasta demostrar lo contrario.
- [HIPÓTESIS] GBP/JPY y pocos instrumentos concentran la ventaja; operar los 16 diluye.
- [INFERENCIA] La calidad A/B/C mide comportamiento del precio tras el cruce, **no P&L**: sin entrada, stop y salida definidos y con costes, no hay esperanza calculable todavía.

---

## Fase 0 — Validación en papel (desde ya, sin pausa)

**Objetivo:** convertir «calidad A» en esperanza en R con reglas exactas.

Reglas fijadas por escrito (reglas_v=1, sin tocarlas durante la muestra; si cambian, sube la versión y la muestra cuenta aparte):
- **Entrada, una sola regla:** solo reversión de banda — BANDA-1 abajo→arriba = compra, BANDA+1 arriba→abajo = venta. Nada de cruces de banda en ruptura ni de cruce de VWAP central. Universo principal: las 13 divisas FX; oro/SP500/NQ en variante aparte, fuera de la estadística principal.
- **Filtro de stop mínimo:** desviación ≥ máx(8 pips, 5×spread); con bandas pegadas al precio el spread domina y no se entra.
- **Salida:** objetivo en el VWAP central (la reversión que la calidad A premia), stop fijo a 1,0×desviación, timeout 240 min o fin de día. **Promediar no**: los datos muestran que empeora el drawdown sin mejorar la esperanza.
- **Horario:** entradas solo 06:00-22:00 CET; fuera de franja no se opera ni en papel.
- **Costes:** spread estimado descontado en cada operación simulada; comisión/margen/depósito del bróker real, DATO PENDIENTE. Si con costes la esperanza muere, muere en papel, gratis.
- **Ops no maduras:** sin velas futuras suficientes quedan ABIERTAS y fuera de estadísticas; nunca se fuerzan a timeout en la última vela.

**Muestra mínima:** 200 operaciones simuladas con las reglas exactas (a ritmo de registro actual, días, no meses) **y** al menos 3 semanas naturales para cubrir regímenes distintos, lo que llegue más tarde.

**Qué se mide:** esperanza en R por operación, winrate, R medio ganador/perdedor, profit factor, drawdown máximo en R, y todo ello por instrumento y por franja. Botijo lo calcula desde el registro y VWAP Lab cada domingo.

**Criterio de paso a Fase 1 (todos):**
1. Esperanza ≥ +0,15 R por operación **después de costes**.
2. Profit factor ≥ 1,3.
3. Drawdown máximo ≤ 8 R en la muestra.
4. Ningún instrumento aporta más del 60 % del beneficio total (si lo aporta, la estrategia es ese instrumento y se asume así).

Si no se cumple: se ajusta **una** variable, se registra el intento y se repite la muestra. Nada de ajustar hasta que salga bonito sin contar intentos: eso es sobreajuste.

## Fase 1 — Cuenta real mínima

**Objetivo:** demostrar que la ejecución real (spread, deslizamiento, psicología) no mata la ventaja.

- **Capital:** el mínimo que permita el lotaje más pequeño con el riesgo fijado, dinero que no toque deuda ni vida. Si ese mínimo duele, aún no es el momento.
- **Riesgo fijo:** 0,5 % del capital por operación. Sin excepciones.
- **Lotaje inicial:** el que dé ese 0,5 % con el stop de la Fase 0, instrumento a instrumento.
- **Límites:** pérdida diaria máxima 2 % (se cierra el día), semanal 4 % (se cierra la semana), mensual 8 % (se vuelve a Fase 0 a revisar).
- **Diario obligatorio:** cada operación al journal el mismo día (archivo del bróker + psicología). Sin diario no hay subida de lotaje, aunque se gane.
- **Solo en días libres o fuera de turno**, sin operar cansado tras el bloque 4-2. El cansancio es una variable de riesgo, no una anécdota.

**Criterio de paso a Fase 2 (todos):**
1. 100 operaciones reales con las reglas, diario completo.
2. Esperanza real ≥ +0,10 R tras costes y deslizamiento.
3. Cero días rompiendo el límite diario; cero operaciones fuera de reglas sin registrar como error.
4. Drawdown real dentro de lo que la Fase 0 predecía (±50 %).

## Fase 2 — Escalado con cabeza

**Objetivo:** subir lotaje por resultados, no por corazonada, y empezar a retirar.

- **Subida de riesgo:** de 0,5 % a 0,75 % y luego a 1 % solo tras bloques de 50 operaciones con esperanza positiva y límites intactos. Nunca más de 1 % por operación en esta meta.
- **Bajada automática:** dos semanas seguidas en negativo o un límite semanal tocado → se baja un escalón. Tocar el límite mensual → vuelta a Fase 1 o a papel.
- **Retirada de beneficio:** al cerrar cada mes en positivo, retirar al menos el 50 % del beneficio a una cuenta separada («montón»). El montón no vuelve a la cuenta de trading: es el embrión de los 10.000 y la prueba de que la estrategia paga.
- **Hitos:** capital de trading ×1,5 → revisar; montón = coste de la primera cuenta de fondeo → Fase 3 puede empezar **en paralelo**, sin abandonar la real.

## Fase 3 — Cuentas de fondeo y réplica

**Objetivo:** replicar solo lo validado, escalonado, hasta acumular 10.000 entre montón y retiros de fondeo.

**Criterios para elegir empresa de fondeo (verificar antes de pagar nada):**
1. Drawdown: ¿estático o trailing? ¿diario y total cuánto? Que el límite diario de la empresa sea **más holgado** que tu límite interno del 2 %; si es más estrecho, tu riesgo baja a su medida o no se compra.
2. Regla de consistencia: si exige que ningún día supere X % del beneficio total, tu estilo de pocos días buenos puede invalidar retiros. Leerla antes.
3. Noticias y fin de semana: ¿permite operar noticias y dejar posiciones? La estrategia VWAP intradía debe encajar sin forzar.
4. Coste total real: evaluación + activación + datos, y política de reembolso con el primer retiro. Nada de comprar con dinero de la deuda.
5. Reputación de pagos: retiros documentados, no solo marketing. Botijo contrasta fuentes antes de cada compra.

**Réplica escalonada:**
- Primera cuenta de fondeo: una sola, riesgo como en Fase 1 (0,5 %), mismas reglas, mismo diario.
- Segunda cuenta solo tras el primer retiro cobrado de la primera. Tercera tras el segundo retiro. Nunca comprar la siguiente con esperanza: se compra con retiros.
- Las cuentas replicadas **no diversifican**: es la misma estrategia y el mismo drawdown a la vez. El riesgo total agregado se vigila como si fuera una sola cuenta grande.
- **Objetivo 10.000:** suma de montón retirado + retiros de fondeo cobrados, no saldo en pantallas. Al llegar, revisión completa de la meta antes de seguir escalando.

## Riesgos y red team — por qué podría estar equivocado

1. **La calidad A no es P&L.** Un 44 % de A puede perder dinero si las C pierden más de lo que las A ganan o si el spread se come la reversión. Por eso la Fase 0 mide R con costes, no porcentajes bonitos.
2. **Registro corto y sobreajuste.** 1.286 cruces en ~2 días es una foto, no una ley. GBP/JPY puede ser el mejor por azar. Muestra de 3 semanas mínimo y contar cada ajuste.
3. **Costes y deslizamiento en M1.** La estrategia vive de movimientos pequeños; spread ancho en horas flojas o en noticias puede invertir la esperanza. Franjas horarias y costes reales en papel.
4. **Correlación entre cuentas replicadas.** Cinco cuentas con la misma estrategia no son cinco ingresos: son el mismo drawdown multiplicado y cinco evaluaciones que se pueden perder el mismo día.
5. **Reglas de fondeo que invalidan.** Consistencia, drawdown trailing, prohibiciones de noticias o de copy entre cuentas pueden anular retiros aunque ganes. Leer condiciones completas antes de pagar; Botijo las contrasta.
6. **Psicología y turnos.** Subir lotaje tras ganar, operar tras el turno, revancha tras un límite tocado: el diario y el post-mortem dominical existen para cazar esto con datos.
7. **Dinero de la vida.** Coste de evaluaciones: ninguna fase se financia con deuda ni con el colchón. Si el montón no da, se espera.

## Checklist semanal (sin pausa, sin prisa)

- **Cada día de mercado:** alertas corriendo, registro creciendo solo. Si operas, diario el mismo día.
- **Domingo (post-mortem):** Botijo revisa registro + VWAP Lab + journal: esperanza en R de la semana, límites tocados, errores etiquetados, criterio de fase ¿se cumple, se mantiene, se retrocede?
- **Cada mes:** retirada del 50 % del beneficio si lo hay; revisión de escalón de riesgo; una sola variable a ajustar como máximo, registrada.
- **Antes de cualquier compra de fondeo:** contraste de reglas y coste por Botijo, decisión de Ruben con el contraste delante.

**Qué revisa Botijo:** integridad del registro y del colector, métricas de VWAP Lab, diario y post-mortem dominical, criterios de paso/retroceso de fase, y aviso claro si un criterio deja de cumplirse. **Qué decide Ruben:** capital, cada subida de escalón, cada compra de fondeo y cada retirada.
