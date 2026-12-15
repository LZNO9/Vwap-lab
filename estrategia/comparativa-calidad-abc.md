# Calidad A/B/C: comparativa de definiciones (2026-12-15)

Preparado para decidir la redefinición que pidió Ruben. **No se ha cambiado
ninguna regla todavía**: el registro y el simulador siguen como están hasta
que él elija.

## Datos

- Fuente: `registro_operaciones_vwap_spot.csv`, corte de velas
  2026-12-15 13:51 CET (colector parado desde esa hora).
- Universo: reversión de banda en las 13 divisas FX
  (BANDA-1 compra / BANDA+1 venta), evaluadas, sin PENDIENTE: **n = 254**.
- R aproximada desde el registro: stop de 1×desviación si el MAE la alcanza
  (−1 R); si llega al VWAP, (distancia − spread estimado) / desviación.
  Timeout sin precio de salida: excluido de la R. Spread estimado del
  simulador Fase 0; spread real del bróker: **DATO PENDIENTE**.

## Hechos

1. **La nota actual está inflada por desviaciones diminutas.** La desviación
   mediana es 5,3 pips y 181 de 254 reversiones (71 %) tienen desviación
   menor de 8 pips: cruces de madrugada o de arranque donde llegar al VWAP
   es casi gratis y el MAE de 15 pips fijos nunca aprieta.
2. Con pips fijos, el 60,2 % sale A pero su R media aproximada es
   **−0,15 R**: la A actual no significa dinero.
3. Con vara normalizada (A: ≤30 min y MAE ≤0,5×desviación; B: ≤90 min y
   MAE ≤1,0×desviación), la A baja al 35,8 % y su R media sube a +0,14 R.
4. **El ranking por divisa cambia**: EUR/USD pasa de 80 % A a 30 %
   (desviación mediana 1,7 pips: su A era un espejismo), GBP/USD 73→36 %,
   EUR/AUD 58→25 %. GBP/JPY sigue arriba pero 67→44 %.
5. En el subconjunto **operable según el plan** (06:00-22:00 CET y
   desviación ≥ máx(8 pips, 5×spread), n = 50), A y B ganan parecido
   (+0,57/+0,55 R con la nota actual; +0,57/+0,65 R normalizada) y la C
   pierde (−0,75 R). Es decir: dentro de lo operable, lo que separa el
   dinero es llegar al VWAP sin tocar el stop, no la velocidad.

## Inferencia

El problema principal no es el umbral de tiempo: es que la nota mezcla
operaciones que el plan nunca tomaría (desviación pequeña, fuera de
horario) con las operables, y juzga todas con pips fijos. Por eso el
VWAP Lab diario puede coronar una divisa por A que en R no gana.

## Propuesta (a decidir por Ruben)

Nota en dos ejes, solo sobre operaciones operables; el resto se marca
**NO OPERABLE** y no cuenta en el ranking:

- **Resultado**: R con stop 1×desviación, objetivo VWAP, spread descontado.
- **Limpieza**: MAE/desviación y minutos al VWAP.
- **A** = R > 0, MAE ≤ 0,5×desviación y ≤30 min.
  **B** = R > 0 sin cumplir todo lo anterior. **C** = R ≤ 0.
- El cruce de VWAP central seguiría registrándose, pero fuera del ranking
  de la estrategia (el plan no lo opera).

Alternativa mínima: mantener A/B/C actual y añadir solo la columna R y el
filtro de operable en los informes diario/semanal.

## Red team

- Muestra corta (13-15 dic) y colector parado: cualquier definición nueva
  se valida con la Fase 0, no con este corte.
- La R aquí es aproximación desde campos del registro, no el simulador
  vela a vela (33 ops cerradas, +0,037 R): sirve para comparar definiciones,
  no para declarar edge.
- Cambiar la nota no cambia la estrategia: si se adopta, sube la versión
  de la nota y el histórico se recalcula para comparar, sin tocar reglas
  de entrada/salida del simulador.
