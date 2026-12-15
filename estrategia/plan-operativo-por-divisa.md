# Plan operativo por divisa — Fase 0 en papel (reglas_v=1, corregido 2026-12-15)

Regla única para todas: esperar alerta de **banda en reversión**
(BANDA-1 compra / BANDA+1 venta; nunca ruptura ni cruce de VWAP central),
solo **06:00-22:00 CET**, con desviación **≥ máx(8 pips, 5×spread)**
(stop mínimo: sin eso el spread domina), entrada al cierre M1, objetivo
VWAP central, stop 1,0×desviación, timeout 240 min o fin de día.
Universo principal: solo las 13 divisas FX. Oro/SP500/NQ van en la
variante aparte `indices_oro`, fuera de la estadística principal.

**Promediar: no.** No lo contempla el plan y los datos no lo compensan:
en la primera pasada el drawdown con promedio fue **16,0 R frente a
11,9 R** sin promediar, y tras la corrección sigue peor (**13,6 R frente
a 8,7 R**) con esperanza prácticamente igual (+0,035 frente a +0,037 R).
Solo se sigue midiendo como variante experimental separada.

## Estado de la muestra (corte de datos 2026-12-15 13:51 CET)

La esperanza histórica de la primera pasada fue **+0,01 R: NO pasa a
Fase 1**. Tras corregir filtros, franja, universo y ops no maduras:
**33 ops cerradas, esperanza +0,037 R, profit factor 1,09, drawdown
8,7 R** (+2 abiertas fuera de estadísticas). Tampoco pasa el criterio
(≥+0,15 R, PF ≥1,3, DD ≤8 R, 200 ops y 3 semanas).

Muestra efectiva pequeña: 33 ops en ~2 días no prueban nada todavía.
GBP/JPY destaca (+0,47 R, 8 ops) pero fue **seleccionada post-hoc**
por ser la mejor del registro corto: puede ser azar. Se sigue midiendo
todo el universo FX sin tocar reglas; nada de concentrar aún.

| Instrumento | n cerradas | Esperanza R | Lectura provisional |
|---|---:|---:|---|
| GBP/JPY | 8 | +0,47 | Candidata, selección post-hoc: vigilar |
| AUD/JPY | 4 | +0,75 | Muestra mínima |
| GBP/CAD | 4 | +0,14 | Muestra mínima |
| GBP/AUD | 6 | +0,11 | Neutro-positivo |
| EUR/AUD | 5 | −0,76 | Negativo, seguir midiendo |
| EUR/USD, GBP/USD, USD/CHF | 1-2 | negativo | Muestra insuficiente |
| USD/JPY, USD/CAD | 1 | positivo | Muestra insuficiente |
| AUD/USD, NZD/USD, EUR/GBP | 0 | — | Sin ops con los filtros: DATO PENDIENTE |
| Oro/SP500/NQ (`indices_oro`) | 20 | −0,05 | Fuera de la principal y de Fase 1 inicial |

## Monto mínimo para Fase 1 (riesgo 0,5 %, lote 0,01, stop percentil 80)

Recalculado con el **percentil 80 del stop** de cada divisa (no la
mediana: el stop malo también hay que pagarlo) y valor del pip a
últimos precios del corte. Divisas sin ops usan el p80 conjunto
(14,6 pips), marcado «pool». Margen (nocional ~1.000 € por 0,01 lote;
a 1:30 ≈33 €), depósito mínimo y comisión del bróker real:
**DATO PENDIENTE**, verificar antes de fondear.

| Instrumento | n | Stop p80 | Riesgo 0,01 lote | Capital mínimo |
|---|---:|---:|---:|---:|
| AUD/JPY | 4 | 10,0 pips | 0,57 € | **115 €** |
| GBP/JPY | 8 | 11,5 pips | 0,66 € | **132 €** |
| GBP/CAD | 4 | 13,3 pips | 0,86 € | 172 € |
| EUR/AUD | 5 | 15,2 pips | 0,91 € | 183 € |
| EUR/USD | 1 | 12,0 pips | 1,12 € | 224 € |
| GBP/USD | 1 | 12,3 pips | 1,15 € | 229 € |
| GBP/AUD | 6 | 20,7 pips | 1,24 € | 249 € |
| USD/JPY | 1 | 22,3 pips | 1,28 € | 256 € |
| USD/CHF | 2 | 12,3 pips | 1,32 € | 263 € |
| AUD/USD | 0 | 14,6 (pool) | 1,36 € | 272 € |
| NZD/USD | 0 | 14,6 (pool) | 1,36 € | 272 € |
| USD/CAD | 1 | 21,1 pips | 1,36 € | 272 € |
| EUR/GBP | 0 | 14,6 (pool) | 1,74 € | 349 € |

Lectura: con **~150-350 €** el lote mínimo respeta el 0,5 % según la
divisa (GBP/JPY: 132 €). Es el mínimo aritmético, no una recomendación
de fondear: primero la Fase 0 tiene que pasar su criterio, y hoy no lo
pasa. La muestra crece sola con el simulador; revisión dominical sin
tocar reglas (si cambian, sube `reglas_v` y la muestra cuenta aparte).
