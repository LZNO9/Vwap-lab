# Travesía banda a banda — medición histórica
Corte de datos: 2026-12-15 13:51 CET (colector parado desde 13:51). Ventana M1 ~38 h (desde 2026-12-13 23:01). Entradas pareadas: 28 (+5 abiertas excluidas). Solo FX 13, 06:00-22:00, reversión de banda, stop 1,0×dev, dev≥máx(8 pips,5×spread), timeout 240, spread estimado descontado.

## Evento travesía completa
Entrada en reversión de una banda → cierre pasa el VWAP → cierre llega a la banda opuesta (niveles móviles). Una posición por instrumento ocupada hasta resolver la salida larga, para comparar salidas sobre las mismas entradas.
- Completa la travesía: **42.9 %** (12/28); llega al VWAP: 53.6 %.
- Tiempo mediano banda→VWAP 16 min; VWAP→banda opuesta 38.0 min; total 64.5 min.
- Rango mediano de las completadas: 20.1 pips = 1.8 desviaciones.
- MAE mediano (todas): 10.8 pips = 0.9 desviaciones.
- Tras llegar al VWAP: no completa el 20.0 %; se da la vuelta tras el VWAP (recruza y se aleja ≥0,5 dev hacia la banda de entrada) el 46.7 %.
- Motivos de resolución larga: {'banda_opuesta': 12, 'fin_dia': 1, 'stop': 13, 'timeout': 2}.

## Tres salidas, misma entrada y stop

| Salida | n | Esperanza R | PF | DD R | Winrate | Min. mediana |
|---|---:|---:|---:|---:|---:|---:|
| vwap_central | 28 | -0.018 | 0.96 | 8.07 | 60.7 % | 41.0 |
| banda_opuesta | 28 | 0.174 | 1.32 | 9.94 | 50.0 % | 64.5 |
| parcial_mitad | 28 | 0.078 | 1.18 | 8.75 | 50.0 % | 64.5 |

## Por divisa

| Divisa | n | Completa % | Llega VWAP % | t banda→VWAP | t VWAP→banda | Rango pips | Rango dev | MAE dev | Tras VWAP no completa % | Esp. banda R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EUR/USD | 1 | 0.0 | 0.0 | None | None | None | None | 1.1 | None | -1.083 |
| GBP/USD | 1 | 0.0 | 0.0 | None | None | None | None | 1.1 | None | -1.098 |
| USD/JPY | 1 | 0.0 | 0.0 | None | None | None | None | 0.5 | None | 0.274 |
| USD/CHF | 2 | 0.0 | 0.0 | None | None | None | None | 0.7 | None | -0.574 |
| AUD/USD | 0 | None | None | None | None | None | None | None | None | None |
| NZD/USD | 0 | None | None | None | None | None | None | None | None | None |
| USD/CAD | 1 | 0.0 | 0.0 | None | None | None | None | 0.4 | None | 0.052 |
| EUR/GBP | 0 | None | None | None | None | None | None | None | None | None |
| EUR/AUD | 5 | 20.0 | 20.0 | 13 | 74 | 30.8 | 1.9 | 1.1 | 0.0 | -0.569 |
| GBP/AUD | 3 | 33.3 | 66.7 | 40.5 | 94 | 42.4 | 1.9 | 1.0 | 50.0 | -0.197 |
| GBP/CAD | 4 | 75.0 | 75.0 | 44 | 14 | 23.9 | 1.9 | 0.9 | 0.0 | 0.864 |
| GBP/JPY | 7 | 57.1 | 85.7 | 9.0 | 28.5 | 20.1 | 1.8 | 0.6 | 33.3 | 0.43 |
| AUD/JPY | 3 | 100.0 | 100.0 | 48 | 40 | 18.1 | 1.8 | 0.3 | 0.0 | 1.613 |

## Criterio de calidad propuesto (travesía) — NO aplicado aún
Umbrales sacados de la distribución real de completadas de esta muestra (percentiles), no a ojo. Propuesta a recalibrar con muestra mayor:
- **A**: completa en ≤48 min (p33), MAE ≤0.26 dev (p50 de completadas), rango ≥1.78 dev (p25).
- **B**: completa en ≤87 min (p75) con MAE ≤0.8 dev (p90).
- **B-**: completa lenta/sucia o llega al VWAP pero no a la banda opuesta.
- **C**: no llega al VWAP (stop/timeout/fin de día antes).
- Reparto en esta muestra: {'A': 2, 'B': 5, 'B-': 8, 'C': 13}.
No se ha cambiado el registro de alertas ni el simulador principal; esto es variante 'travesia' separada de medición.

## Honestidad / limitaciones
- Muestra corta (~38 h, un régimen, divisas correlacionadas): n por divisa pequeño, cualquier ranking es ruido y hay selección post-hoc si se elige la mejor divisa con estos datos.
- Spread estimado, sin comisión ni deslizamiento; entrada al cierre del cruce aunque la alerta llega cada 15 min: en real la entrada será peor.
- Bandas móviles: la banda opuesta se aleja si la desviación crece; completar exige más que 2 desviaciones de la entrada cuando la volatilidad intradía sube.
- DD en R suma operaciones como secuenciales; posiciones simultáneas correlacionadas hacen el DD en % de capital distinto (no calculado).
- Timeout 240 min heredado de Fase 0: travesías más lentas cuentan como no completadas.
