# Rango completo y lotes parciales — medición
Corte 2026-12-15 13:51 CET (colector parado). Reutiliza las 28 entradas pareadas de la travesía banda a banda (FX 13, 06:00-22:00, reversión de banda, dev≥máx(8 pips,5×spread), stop 1,0×dev, timeout 240, spread estimado descontado, bandas móviles, paso por cierre M1). Muestra pequeña, un régimen: todo es provisional.

## 1. Rango completo: banda → VWAP → banda opuesta
Completa el **42,9 %** (12/28). En las completadas:
- Banda→VWAP: mediana **14,5 min** (p25 9, p75 44, máx 98).
- VWAP→banda opuesta: mediana **38 min** (p25 19, p75 55).
- Total banda→banda: mediana **64,5 min** (p25 47, p75 87, rango 21-168). El segundo tramo tarda más del doble que el primero.

Por dirección (n pequeño, no concluir asimetría):
| Dirección | n | Completa % | t a VWAP med | t VWAP→banda med | Total med |
|---|---:|---:|---:|---:|---:|
| Positiva→negativa (BANDA+1 venta) | 19 | 36,8 | 32 | 19 | 60 |
| Negativa→positiva (BANDA-1 compra) | 9 | 55,6 | 13 | 70 | 87 |

Por divisa con alguna travesía (resto n≤2 o sin completar): GBP/JPY n=7 completa 57,1 %, total mediano 37,5 min (la más rápida); GBP/CAD n=4, 75 %, 48 min; AUD/JPY n=3, 100 %, 88 min; GBP/AUD n=3, 33 %, 110 min; EUR/AUD n=5, 20 %, 87 min. Ranking = ruido con estos n.

## 2. Toca desviación → llega al VWAP (sin exigir completar)
Llega al VWAP antes de stop/timeout el **53,6 %** (15/28). Tiempos de las que llegan: mediana **16 min**, media 35,2, p25 9, p75 48, máx 111. Es decir: la mitad de las que llegan lo hace en ≤16 min, pero la cola es larga; si a los ~48 min no ha llegado, está en el cuartil lento.
Por dirección: venta desde BANDA+1 llega 47,4 % (mediana 32 min); compra desde BANDA-1 llega 66,7 % (mediana 14,5 min, con un caso de 111).

## 3. Lotes parciales, mismo riesgo total
Supuesto de costes: cada pata paga spread proporcional a su tamaño, así que el coste total es el mismo que 1 lote (ya descontado en cada R). Si el bróker cobra comisión fija por ticket, 2-3 lotes pagarían 2-3 comisiones: DATO PENDIENTE verificar. Sin deslizamiento.

| Esquema | Esperanza R | PF | DD R | Winrate neto % | Al menos una pata cobra % | Exposición ponderada med (min) |
|---|---:|---:|---:|---:|---:|---:|
| 1 lote todo a banda | **+0,174** | 1,32 | 9,94 | 50,0 | 50,0 | 64,5 |
| 3 lotes: 1 VWAP + 2 banda | +0,110 | 1,23 | 9,15 | 50,0 | 60,7 | 54,7 |
| 2 lotes: 1 VWAP + 1 banda | +0,078 | 1,18 | 8,75 | 50,0 | 60,7 | 51,5 |
| 3 lotes: 2 VWAP + 1 banda | +0,046 | 1,11 | 8,35 | 53,6 | 60,7 | 46,3 |
| Todo a VWAP | −0,018 | 0,96 | 8,07 | 60,7 | 60,7 | 41,0 |

Lectura: en esta muestra, cada pata que se corta en el VWAP resta esperanza (−0,064 R por cada tercio movido de banda a VWAP) y a cambio baja el drawdown y sube el % de veces que algo cobra (50 % → 60,7 %). El esquema 3 lotes 1+2 es el compromiso: conserva el 63 % de la esperanza del todo-banda con DD menor y cobro parcial en 6 de cada 10. Pero ojo: la ventaja del todo-banda viene de muy pocas operaciones (revisión previa: t=1,24, un día manda); con n=28 ningún esquema está demostrado. La decisión entre esquemas es de perfil (esperanza vs suavidad), no de ventaja probada.

## Limitaciones
- n=28, ~38 h, un régimen, divisas correlacionadas; DD secuencial sin correlación simultánea.
- Spread estimado, sin comisión por ticket ni deslizamiento; entrada al cierre del cruce pese a alerta cada 15 min.
- Bandas móviles: el objetivo banda opuesta no es precio fijo colocable al entrar; exige vigilancia o TP recalculado.
- Timeout 240 y fin de día truncan travesías lentas.
- Siguiente paso: medir los cinco esquemas en paralelo durante la Fase 0 (200 ops / 3 semanas) y decidir con la diferencia pareada.
