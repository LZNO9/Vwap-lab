# Estrategia VWAP — investigación en papel

Trabajo de investigación sobre una estrategia de reversión a la media con
VWAP diario y bandas de ±1,00 desviación, medido sobre precio spot con
velas de 1 minuto. **Es investigación en papel: no es consejo de
inversión, no promete beneficios y ninguna fase pasa a dinero real sin
cumplir antes su criterio medible.**

## Piezas

- `plan-de-ataque-vwap-fondeo.md` / `.json` — plan por fases: validación
  en papel, cuenta real mínima, escalado de lotaje por resultados y
  réplica en cuentas de fondeo, con criterios de paso y red team.
- `plan-operativo-por-divisa.md` — tabla operativa por divisa, capital
  mínimo por instrumento y veredicto provisional de la muestra.
- `travesia-banda-a-banda.md` / `.json` — el recorrido completo de banda
  a banda pasando por el VWAP: cuánto completa, cuánto tarda y tres
  salidas comparadas con la misma entrada y el mismo stop.
- `rango-completo-y-lotes-parciales.md` / `.json` — tiempos de la
  travesía y esquemas de lotes parciales (cortar una parte en el VWAP y
  dejar correr el resto a la banda opuesta) con el mismo riesgo total.
- `comparativa-calidad-abc.md` / `.json` — por qué la nota de calidad
  A/B/C con pips fijos infla resultados y propuesta de nota en dos ejes
  (resultado en R + limpieza), solo sobre operaciones operables.
- `codigo/simulador_fase0.py` — simulador en papel de la Fase 0.
- `codigo/travesia_banda_a_banda.py` — medición de la travesía completa
  como variante separada; no toca el registro de alertas.

## Reglas congeladas (Fase 0)

- Solo reversión de banda: compra en banda −1, venta en banda +1.
- Solo divisas FX principales, entradas 06:00–22:00 CET.
- Stop de 1,0 × desviación, con mínimo de máx(8 pips, 5 × spread).
- Objetivo principal en el VWAP central; la banda opuesta y los lotes
  parciales se miden en paralelo como variantes, sin cambiar la
  principal hasta completar la muestra.
- Costes estimados descontados (spread); comisión y deslizamiento aún
  sin incluir.
- Promediar solo como variante experimental separada: en la muestra
  actual no compensa (mismo resultado, más drawdown).
- Muestra mínima antes de decidir: 200 operaciones simuladas y
  3 semanas. Criterio de paso: esperanza ≥ +0,15 R tras costes, profit
  factor ≥ 1,3 y drawdown ≤ 8 R.

## Estado

Muestra corta (días, un solo régimen): los números de estos informes
son provisionales y cualquier lectura por divisa es ruido hasta
completar la Fase 0. La calidad A de banda no equivale a beneficio.
