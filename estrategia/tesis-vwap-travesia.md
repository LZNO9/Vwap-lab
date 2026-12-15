# Tesis VWAP: la travesía banda a banda

*Trabajo de Ruben con Botijo, 15 de diciembre de 2026. Investigación en papel:
esto no es consejo de inversión ni una promesa de beneficio. Todo lo que sigue
está por demostrar con la muestra de la Fase 0.*

## Hipótesis, en una frase

**El rango completo de banda a banda pasando por el VWAP paga más que salir
en el VWAP central, y esa ventaja se puede medir con certeza en tiempo y en
desviación: cuánto tarda la travesía, cuánto rango recorre y cuánto se va en
contra antes de completarla.**

## Mecanismo propuesto

El VWAP diario es el precio medio ponderado por volumen de la sesión, y sus
bandas de ±1 desviación marcan dónde el precio está estirado respecto a ese
promedio. La hipótesis de fondo es reversión a la media intradía: cuando el
precio toca una banda y gira (reversión, no ruptura), tiende a volver hacia el
VWAP; y la pregunta de esta tesis es si, una vez de vuelta en el centro, el
movimiento suele continuar hasta la banda opuesta con suficiente frecuencia y
rango para que dejar correr pague más que cobrar en el centro. El segundo
tramo (VWAP → banda opuesta) es donde se gana o se devuelve el dinero: es más
lento que el primero y exige aguantar el recruce del VWAP sin salir.

## Hechos: la evidencia actual, con su muestra exacta

Todo medido sobre precio spot cTrader M1 (nada de futuros: ese VWAP va
desplazado), corte 2026-12-15 13:51 CET, ventana de ~38 horas, un solo régimen
de mercado. Muestra pequeña: estos números describen dos días, no una ley.

**La travesía (28 entradas pareadas, 13 divisas FX, 06:00-22:00 CET,
reversión de banda, stop 1,0×desviación, timeout 240 min, spread estimado
descontado):**

- Completa banda a banda el **42,9 %** (12/28); llega al VWAP el 53,6 %
  (15/28). De las que llegan al VWAP, completa el 80 %.
- Tiempos medianos: banda→VWAP **14,5-16 min**; VWAP→banda opuesta
  **38 min**; total **64,5 min** (p25 47, p75 87). El segundo tramo tarda
  más del doble que el primero.
- Rango mediano de las completadas: **20,1 pips = 1,8 desviaciones**
  (no 2,0: la banda opuesta es móvil y se aleja si la desviación crece).
- Excursión adversa máxima mediana: 10,8 pips = 0,9 desviaciones.
- GBP/JPY es la travesía más rápida con algo de muestra (n=7, completa
  57,1 %, total mediano 37,5 min), pero fue elegida mirando estos mismos
  datos: selección post-hoc, puede ser azar.

**Tres salidas, misma entrada y mismo stop (n=28):**

| Salida | Esperanza R | Profit factor | Drawdown R | Winrate |
|---|---:|---:|---:|---:|
| VWAP central | −0,018 | 0,96 | 8,07 | 60,7 % |
| Banda opuesta | **+0,174** | 1,32 | 9,94 | 50,0 % |
| Parcial mitad | +0,078 | 1,18 | 8,75 | 50,0 % |

**Esquemas de lotes, mismo riesgo total:** 1 lote todo a banda +0,174 R
(cobra algo el 50 % de las veces); 3 lotes con 1 cortado en VWAP y 2
corriendo +0,110 R (cobra algo el 60,7 %, drawdown menor); 2 lotes 1+1
+0,078 R; 3 lotes 2+1 +0,046 R; todo a VWAP −0,018 R. Cada tercio cortado
en el VWAP resta unos 0,064 R de esperanza a cambio de suavidad y cobro
parcial más frecuente.

**La calidad A/B/C actual no mide dinero** (254 reversiones de banda
evaluadas): con pips fijos el 60,2 % sale A pero su R media aproximada es
−0,15 R, porque el 71 % de las reversiones tiene desviación menor de 8 pips
y llegar al VWAP ahí es casi gratis. Con la vara normalizada por desviación,
la A baja al 35,8 % y su R media sube a +0,14 R. En el subconjunto operable
del plan (n=50), lo que separa el dinero es llegar al VWAP sin tocar el stop,
no la velocidad.

**La Fase 0 principal hoy no pasa su criterio:** 33 operaciones cerradas,
esperanza +0,037 R, profit factor 1,09, drawdown 8,7 R, frente a lo exigido
(≥+0,15 R, PF ≥1,3, DD ≤8 R, 200 ops y 3 semanas).

## Inferencias (razonables, no demostradas)

- La ventaja aparente de la banda opuesta (+0,174 R) depende de muy pocas
  operaciones: la revisión independiente encontró que casi todo el resultado
  viene de 5 operaciones de una mañana (t=1,24, no significativo). Es una
  señal prometedora, no evidencia.
- Cortar un lote en el VWAP es una decisión de perfil (esperanza contra
  suavidad), no de ventaja probada. El esquema 1+2 conserva el 63 % de la
  esperanza del todo-banda con menos drawdown.
- Promediar no compensa: misma esperanza con casi el doble de drawdown
  (13,6 R frente a 8,7 R tras correcciones). Queda solo como variante
  experimental separada.

## Hipótesis por validar

1. La diferencia pareada banda−VWAP se mantiene ≥+0,10 R por operación al
   completar la muestra, con significación suficiente.
2. La travesía tiene tiempos y rangos lo bastante estables por divisa para
   que «certeza en tiempo y desviación» sea un criterio operable, no una
   descripción del pasado.
3. La calidad redefinida (resultado en R + limpieza, solo sobre operables)
   ordena las operaciones por dinero mejor que la A/B/C actual.

## Qué refutaría la tesis

- Al completar 200 operaciones y 3 semanas, la diferencia pareada entre
  salir en banda opuesta y salir en VWAP es ≤0 o indistinguible de cero.
- La esperanza tras costes reales (spread del bróker, comisión, deslizamiento)
  queda por debajo de +0,15 R o el drawdown supera 8 R: no hay paso a cuenta
  real aunque la travesía «se vea» bonita.
- Los tiempos de travesía resultan tan dispersos por régimen que ningún
  umbral de tiempo/desviación separa las buenas de las malas fuera de la
  muestra con la que se fijaron.
- La ventaja se concentra en una sola divisa o en un solo tipo de día y
  desaparece en el resto del universo: era selección post-hoc, no mecanismo.

## Reglas congeladas de la Fase 0 (reglas_v=1)

- Solo reversión de banda: BANDA-1 compra / BANDA+1 venta. Nunca ruptura ni
  cruce de VWAP central.
- Solo 06:00-22:00 CET, desviación ≥ máx(8 pips, 5×spread), entrada al
  cierre M1, stop 1,0×desviación, timeout 240 min o fin de día.
- Universo principal: 13 divisas FX. Oro/SP500/NQ en variante aparte, fuera
  de la estadística principal.
- Las tres salidas y los cinco esquemas de lotes se miden en paralelo sobre
  las mismas entradas, sin tocar reglas hasta completar la muestra. Si una
  regla cambia, sube la versión y la muestra cuenta aparte.
- Criterio de paso a cuenta real: 200 operaciones simuladas **y** 3 semanas,
  esperanza ≥+0,15 R tras costes, profit factor ≥1,3, drawdown ≤8 R.

## Calidad propuesta (no aplicada aún)

Dos ejes, solo sobre operaciones operables; el resto se marca NO OPERABLE:
resultado en R y limpieza (MAE/desviación y minutos al VWAP). A = R>0,
MAE ≤0,5×desviación y ≤30 min; B = R>0 sin cumplir todo; C = R≤0. Para la
travesía, umbrales por percentiles de las completadas de esta muestra
(A: completa en ≤48 min, MAE ≤0,26 dev, rango ≥1,78 dev), congelados ahora
y juzgados solo con datos futuros, porque sacarlos y aplicarlos a la misma
muestra es circular.

## Riesgos y red team

- **Muestra corta y un régimen:** ~38 horas, divisas correlacionadas, la
  muestra efectiva es menor que el n nominal. Un día manda en el resultado.
- **Costes optimistas:** spread estimado único, sin comisión por ticket
  (DATO PENDIENTE: con 2-3 lotes puede pagar 2-3 comisiones), sin
  deslizamiento, y entrada al cierre del cruce aunque la alerta llega cada
  15 minutos. En real la entrada será peor.
- **Objetivo no colocable:** la banda opuesta es móvil; al entrar no se conoce
  el precio de salida. Exige vigilancia continua o TP recalculado, no una
  orden fija, y eso choca con operar entre turnos.
- **Drawdown secuencial:** suma R como si las operaciones fueran una tras
  otra; posiciones simultáneas correlacionadas (todos los cruces GBP a la
  vez) hacen el drawdown en % de capital otro número, aún no calculado.
- **La calidad A no es P&L** y el ranking por divisa con la nota actual puede
  coronar espejismos (EUR/USD: 80 % A con desviación mediana de 1,7 pips).
- **Psicología y turnos:** la salida larga cobra solo la mitad de las veces y
  aguanta ~65 minutos; operar cansado tras el bloque 4-2 es una variable de
  riesgo, no una anécdota.
- **Capital:** el mínimo aritmético para lote 0,01 con riesgo 0,5 % va de
  115 € (AUD/JPY) a 349 € (EUR/GBP), GBP/JPY 132 €, con stop percentil 80.
  Es aritmética, no recomendación de fondear, y nunca compite con la deuda
  ni con el colchón.

## Qué falta para creerla

Completar la Fase 0 tal cual está congelada: **200 operaciones y 3 semanas**
de spot, midiendo en paralelo las tres salidas y los cinco esquemas, con
costes cada vez más reales y el colector dejando velas cada día. Decidir
entonces por la diferencia pareada con su intervalo, no por la esperanza
suelta de una mañana buena. Si la tesis sobrevive a eso, pasa a cuenta real
mínima con riesgo 0,5 % y límites duros; si no, se archiva con lo aprendido
y el proceso sigue siendo el activo.

---

*Fuentes: plan-de-ataque-vwap-fondeo.md, plan-operativo-por-divisa.md,
travesia-banda-a-banda.md, rango-completo-y-lotes-parciales.md y
comparativa-calidad-abc.md, todos del 2026-12-15. Crédito: trabajo de Ruben
con Botijo.*
