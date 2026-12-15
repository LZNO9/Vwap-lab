#!/usr/bin/env python3
"""Simulador Fase 0 en papel — estrategia VWAP de Ruben. SIN operaciones reales.

Reglas v1 (reglas_v=1, fijas durante la muestra; corregidas 2026-12-15 tras
revisión de solo lectura):
- Entrada SOLO reversión de banda: BANDA-1 abajo->arriba = COMPRA,
  BANDA+1 arriba->abajo = VENTA. Nada de cruce de VWAP central ni de
  cruces de banda en dirección de ruptura. Una sola regla de entrada.
- Universo principal: solo divisas FX operables en Fase 1 (13 pares).
  Oro/SP500/NQ van en la variante aparte «indices_oro», nunca en la
  estadística principal. «experimental_promedio» (solo FX) mide una
  adición a -0,5R; el plan NO contempla promediar en la principal.
- Franja de entrada: 06:00-22:00 CET. Fuera de franja no se entra.
- Stop mínimo / filtro de desviación: dev >= max(8 pips, 5 x spread).
  Evita bandas pegadas al precio (stop ridículo, spread dominante).
- Entrada al cierre de la vela M1 del cruce. Una posición por instrumento.
- Salida: objetivo VWAP central (cierre que vuelve al VWAP), stop fijo a
  1,0 x desviación (dev) desde la entrada, timeout 240 min al cierre, o
  fin de día (último cierre antes del cambio de fecha CET, solo si la
  vela del día siguiente existe y lo confirma). Si stop y objetivo caen
  en la misma vela, se asume stop primero.
- Ops no maduras: si los datos se acaban antes de objetivo/stop/timeout/
  fin_dia confirmado, la op queda estado=ABIERTA, sin resultado y FUERA
  de las estadísticas. Nunca timeout forzado en la última vela.
- Costes: spread estimado por instrumento (configurable abajo), descontado
  una vez por operación en pips -> R. Comisión/margen/depósito mínimo del
  bróker real: DATO PENDIENTE, no incluidos.
- Velas rancias: si la última vela cerrada tiene >5 min (como el script
  de alertas), NO se simula y se dice. Excepción explícita
  --permitir-rancias para regeneración histórica con corte declarado.
- Reproducibilidad/huérfanas: cada ejecución regenera desde la ventana
  de velas disponible. Filas previas que ya no salen (filtros, ventana o
  reglas antiguas sin versión) quedan estado=HUERFANA, fuera de
  estadísticas, conservadas en el CSV. Clave: id+variante+reglas_v.
  Cada ejecución deja copia fechada en respaldos/ y resumen md+json.
  LIMITACIÓN: si el CSV M1 es una ventana móvil corta, las ops cerradas
  que salgan de ventana pasarían a HUERFANA y la muestra no acumularía;
  hay que archivar el M1 diario y pasarlo con --csv repetido.

Uso:
  python3 simulador_fase0.py                  # descarga M1 de la fuente local
  python3 simulador_fase0.py --csv a.csv --csv b.csv
  python3 simulador_fase0.py --permitir-rancias  # solo histórico
Salida: registro_simulado_fase0.csv, resumen_fase0.md/.json, respaldos/.
"""
import argparse, csv, json, os, shutil, statistics, sys
from datetime import datetime, timezone
sys.path.insert(0, "RUTA_LOCAL_ALERTAS_VWAP")
import alertas_vwap_spot as base  # descarga M1, VWAP, detección de cruces

AQUI = os.path.dirname(os.path.abspath(__file__))
REGISTRO = os.path.join(AQUI, "registro_simulado_fase0.csv")
RESPALDOS = os.path.join(AQUI, "respaldos")
REGLAS_V = 1
FX = ["EUR/USD","GBP/USD","USD/JPY","USD/CHF","AUD/USD","NZD/USD","USD/CAD",
      "EUR/GBP","EUR/AUD","GBP/AUD","GBP/CAD","GBP/JPY","AUD/JPY"]
NO_FX = ["XAU/USD","SP500","NQ"]
SPREAD_PIPS = {  # estimación configurable; sustituir por spread real del bróker
    "EUR/USD":1.0,"GBP/USD":1.2,"USD/JPY":1.0,"USD/CHF":1.2,"AUD/USD":1.2,
    "NZD/USD":1.5,"USD/CAD":1.5,"EUR/GBP":1.2,"EUR/AUD":2.0,"GBP/AUD":2.5,
    "GBP/CAD":2.5,"GBP/JPY":2.0,"AUD/JPY":1.8,"XAU/USD":3.0,"SP500":1.5,"NQ":2.0}
CAMPOS = ["id","variante","reglas_v","estado","fecha_corte_datos",
          "fecha_hora_cet","instrumento","nivel","direccion",
          "entrada","vwap_entrada","dev_pips","stop_pips","spread_pips",
          "salida","motivo_salida","minutos","resultado_pips","resultado_R"]

def simular(inst, velas, variante, corte):
    base.con_vwap(velas)
    p = base.pip(inst); spread = SPREAD_PIPS.get(inst, 2.0)
    ops = []; ocupado_hasta = -1
    for op in base.detectar(inst, velas):
        revers = (op["nivel"]=="BANDA-1" and op["direccion"]=="COMPRA") or \
                 (op["nivel"]=="BANDA+1" and op["direccion"]=="VENTA")
        if not revers: continue
        i = op["_idx"]
        if i <= ocupado_hasta: continue
        hora = velas[i]["ts"].astimezone(base.MADRID).hour
        if not (6 <= hora < 22): continue  # franja 06:00-22:00 CET
        entrada = op["precio"]; signo = 1 if op["direccion"]=="COMPRA" else -1
        dev_pips = abs(op["banda_mas1"]-op["vwap"])/p
        if dev_pips < max(8.0, 5*spread): continue  # stop mínimo
        stop_pips = dev_pips  # 1,0 x desviación
        stop = entrada - signo*stop_pips*p
        salida = motivo = None; minutos = None
        promedio = False; precio_prom = None
        dia_i = velas[i]["ts"].astimezone(base.MADRID).date()
        for j in range(i+1, len(velas)):
            v = velas[j]
            if v["ts"].astimezone(base.MADRID).date() != dia_i:
                # fin_dia solo confirmado porque existe vela del día siguiente
                salida, motivo = velas[j-1]["close"], "fin_dia"; minutos = j-1-i; break
            minutos = j-i
            adv = -signo*((v["low"] if signo>0 else v["high"])-entrada)/p
            if variante=="experimental_promedio" and not promedio and adv >= 0.5*stop_pips:
                promedio = True; precio_prom = entrada - signo*0.5*stop_pips*p
            toca_stop = v["low"] <= stop if signo>0 else v["high"] >= stop
            if toca_stop:
                salida, motivo = stop, "stop"; break
            paso_vwap = v["close"] >= v["vwap"] if signo>0 else v["close"] <= v["vwap"]
            if paso_vwap:
                salida, motivo = v["close"], "vwap"; break
            if minutos >= 240:
                salida, motivo = v["close"], "timeout"; break
        fila = {"id":op["id"],"variante":variante,"reglas_v":REGLAS_V,
            "fecha_corte_datos":corte,
            "fecha_hora_cet":op["fecha_hora_cet"],"instrumento":inst,
            "nivel":op["nivel"],"direccion":op["direccion"],
            "entrada":f"{entrada:.5f}","vwap_entrada":f"{op['vwap']:.5f}",
            "dev_pips":round(dev_pips,1),"stop_pips":round(stop_pips,1),
            "spread_pips":spread}
        if salida is None:
            # No madura: ABIERTA, sin resultado, fuera de estadísticas.
            fila.update({"estado":"ABIERTA","salida":"","motivo_salida":"",
                         "minutos":"","resultado_pips":"","resultado_R":""})
            ocupado_hasta = len(velas)  # no se sabe cuándo saldría
        else:
            ocupado_hasta = i + minutos
            res_pips = signo*(salida-entrada)/p - spread
            res_R = res_pips/stop_pips
            if variante=="experimental_promedio" and promedio:
                res2 = signo*(salida-precio_prom)/p - spread
                res_R = (res_pips + res2)/stop_pips
                res_pips = res_pips + res2
            fila.update({"estado":"CERRADA","salida":f"{salida:.5f}",
                "motivo_salida":motivo,"minutos":minutos,
                "resultado_pips":round(res_pips,1),
                "resultado_R":round(res_R,3)})
        ops.append(fila)
    return ops

def stats(ops):
    ops = [o for o in ops if o.get("estado")=="CERRADA"]
    if not ops: return {"n":0}
    r = [float(o["resultado_R"]) for o in ops]
    gan = [x for x in r if x>0]; per = [x for x in r if x<=0]
    eq = pico = dd = 0.0
    for x in r: eq += x; pico = max(pico,eq); dd = max(dd,pico-eq)
    stops = sorted(float(o["stop_pips"]) for o in ops)
    return {"n":len(r),"esperanza_R":round(statistics.mean(r),3),
        "winrate_%":round(100*len(gan)/len(r),1),
        "profit_factor":round(sum(gan)/abs(sum(per)),2) if per and sum(per)!=0 else None,
        "total_R":round(sum(r),1),"drawdown_R":round(dd,1),
        "stop_mediano_pips":round(statistics.median(stops),1),
        "stop_p80_pips":round(percentil(stops,80),1)}

def percentil(ordenados, q):
    if not ordenados: return None
    if len(ordenados)==1: return ordenados[0]
    k = (len(ordenados)-1)*q/100; f = int(k)
    return ordenados[f] + (ordenados[min(f+1,len(ordenados)-1)]-ordenados[f])*(k-f)

def valor_pip_eur(inst, precios):
    """€ por pip con lote 0,01 (1.000 uds. base), a últimos precios."""
    eur = {"EUR":1.0}
    if "EUR/USD" in precios: eur["USD"] = 1/precios["EUR/USD"]
    if "EUR/GBP" in precios: eur["GBP"] = 1/precios["EUR/GBP"]
    if "EUR/AUD" in precios: eur["AUD"] = 1/precios["EUR/AUD"]
    if "USD/JPY" in precios and "USD" in eur: eur["JPY"] = eur["USD"]/precios["USD/JPY"]
    if "USD/CHF" in precios and "USD" in eur: eur["CHF"] = eur["USD"]/precios["USD/CHF"]
    if "USD/CAD" in precios and "USD" in eur: eur["CAD"] = eur["USD"]/precios["USD/CAD"]
    if "NZD/USD" in precios and "USD" in eur: eur["NZD"] = precios["NZD/USD"]*eur["USD"]
    cotizada = inst.split("/")[1]
    if cotizada not in eur: return None
    return 1000*base.pip(inst)*eur[cotizada]

def capital_minimo(filas, precios):
    """Capital para riesgo 0,5% con lote 0,01 y stop p80, por divisa FX."""
    principal = [r for r in filas if r["variante"]=="principal" and r["estado"]=="CERRADA"]
    stops_pool = sorted(float(r["stop_pips"]) for r in principal)
    p80_pool = percentil(stops_pool,80) if stops_pool else None
    tabla = {}
    for inst in FX:
        ops = [r for r in principal if r["instrumento"]==inst]
        stops = sorted(float(r["stop_pips"]) for r in ops)
        p80 = percentil(stops,80) if stops else p80_pool
        vp = valor_pip_eur(inst, precios)
        riesgo = p80*vp if (p80 and vp) else None
        tabla[inst] = {"n":len(ops),
            "stop_p80_pips":round(p80,1) if p80 else None,
            "p80_estimado_pool": not bool(stops),
            "valor_pip_eur_001":round(vp,3) if vp else None,
            "riesgo_eur_001":round(riesgo,2) if riesgo else None,
            "capital_min_eur_riesgo_05":round(riesgo/0.005) if riesgo else None}
    return tabla

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", action="append")
    ap.add_argument("--permitir-rancias", action="store_true",
                    help="solo regeneración histórica con corte declarado")
    args = ap.parse_args()
    paths = args.csv or [base.descargar_m1()]
    if not paths or not paths[0]:
        print("Sin velas M1 en la fuente local."); return 2
    por_inst = {}
    for path in paths:
        for inst, velas in base.leer_velas(path).items():
            vistos = {v["ts"] for v in por_inst.get(inst,[])}
            por_inst.setdefault(inst,[]).extend(v for v in velas if v["ts"] not in vistos)
    for inst in por_inst: por_inst[inst].sort(key=lambda x:x["ts"])
    if not por_inst:
        print("El CSV de velas está vacío o sin velas cerradas."); return 2
    ultima = max(v[-1]["ts"] for v in por_inst.values())
    edad = (datetime.now(timezone.utc)-ultima).total_seconds()/60
    rancias = edad > 5
    if rancias:
        print(f"⚠️ Velas rancias: última vela cerrada {ultima.astimezone(base.MADRID):%d/%m %H:%M} CET "
              f"(hace {edad:.0f} min).")
        if not args.permitir_rancias:
            print("No simulo con velas rancias. Revisa el colector; para "
                  "regeneración histórica usa --permitir-rancias.")
            return 3
        print("Regeneración histórica autorizada: corte declarado en cada fila.")
    # Regeneración reproducible desde la ventana actual
    nuevas = {}
    for inst, velas in sorted(por_inst.items()):
        corte = velas[-1]["ts"].astimezone(base.MADRID).strftime("%Y-%m-%d %H:%M")
        variantes = ("principal","experimental_promedio") if inst in FX else ("indices_oro",)
        for variante in variantes:
            for op in simular(inst, list(velas), variante, corte):
                nuevas[(op["id"],variante,str(REGLAS_V))] = op
    # Huérfanas: filas previas que ya no salen quedan marcadas y fuera
    huerfanas = 0
    if os.path.exists(REGISTRO):
        with open(REGISTRO, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                clave = (r["id"], r["variante"], str(r.get("reglas_v") or 0))
                if clave not in nuevas:
                    r = {k:r.get(k,"") for k in CAMPOS}
                    r["reglas_v"] = r["reglas_v"] or 0
                    r["estado"] = "HUERFANA"
                    nuevas[clave] = r; huerfanas += 1
    filas = sorted(nuevas.values(),
                   key=lambda r:(r["fecha_hora_cet"],r["instrumento"],r["variante"],str(r["reglas_v"])))
    with open(REGISTRO,"w",newline="",encoding="utf-8") as f:
        w = csv.DictWriter(f,fieldnames=CAMPOS); w.writeheader()
        for r in filas: w.writerow({k:r.get(k,"") for k in CAMPOS})
    os.makedirs(RESPALDOS, exist_ok=True)
    sello = datetime.now(base.MADRID).strftime("%Y%m%d-%H%M%S")
    shutil.copyfile(REGISTRO, os.path.join(RESPALDOS, f"registro_simulado_fase0_{sello}.csv"))
    precios = {inst:v[-1]["close"] for inst,v in por_inst.items()}
    resumen = {"generado_cet":datetime.now(base.MADRID).strftime("%Y-%m-%d %H:%M"),
        "corte_datos_cet":ultima.astimezone(base.MADRID).strftime("%Y-%m-%d %H:%M"),
        "velas_rancias":rancias,"edad_min":round(edad),
        "reglas_v":REGLAS_V,"huerfanas":huerfanas,
        "abiertas":sum(1 for r in filas if r["estado"]=="ABIERTA"),
        "variantes":{},"principal_por_divisa":{},
        "capital_minimo_p80":capital_minimo(filas, precios),
        "nota_capital":"Riesgo 0,5% lote 0,01 stop p80. Margen (nocional ~1.000€/0,01 lote; a 1:30 ≈33€), depósito mínimo y comisión del bróker: DATO PENDIENTE."}
    for variante in ("principal","experimental_promedio","indices_oro"):
        resumen["variantes"][variante] = stats([r for r in filas if r["variante"]==variante])
    for inst in FX:
        resumen["principal_por_divisa"][inst] = stats(
            [r for r in filas if r["variante"]=="principal" and r["instrumento"]==inst])
    with open(os.path.join(AQUI,"resumen_fase0.json"),"w",encoding="utf-8") as f:
        json.dump(resumen,f,ensure_ascii=False,indent=1)
    lineas = [f"# Resumen Fase 0 — reglas_v={REGLAS_V}",
        f"Generado {resumen['generado_cet']} CET · corte de datos {resumen['corte_datos_cet']} CET"
        + (f" · ⚠️ velas rancias ({resumen['edad_min']} min, regeneración histórica)" if rancias else ""),
        f"Abiertas (fuera de stats): {resumen['abiertas']} · Huérfanas: {huerfanas}",""]
    for variante, s in resumen["variantes"].items():
        lineas.append(f"- **{variante}**: {json.dumps(s,ensure_ascii=False)}")
    lineas += ["","## Principal por divisa (solo CERRADA)","",
        "| Divisa | n | Esperanza R | PF | DD R | Stop p80 | Capital mín. p80 |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for inst in FX:
        s = resumen["principal_por_divisa"][inst]; c = resumen["capital_minimo_p80"][inst]
        lineas.append(f"| {inst} | {s.get('n',0)} | {s.get('esperanza_R','—')} | "
            f"{s.get('profit_factor','—')} | {s.get('drawdown_R','—')} | "
            f"{c['stop_p80_pips']}{' (pool)' if c['p80_estimado_pool'] else ''} | "
            f"{c['capital_min_eur_riesgo_05']} € |")
    lineas += ["",resumen["nota_capital"]]
    with open(os.path.join(AQUI,"resumen_fase0.md"),"w",encoding="utf-8") as f:
        f.write("\n".join(lineas)+"\n")
    for variante, s in resumen["variantes"].items():
        print(variante, json.dumps(s, ensure_ascii=False))
    print(f"Registro: {len(filas)} filas ({resumen['abiertas']} abiertas, "
          f"{huerfanas} huérfanas) en {REGISTRO}; resumen md+json guardado.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
