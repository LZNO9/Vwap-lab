#!/usr/bin/env python3
"""Variante 'travesia' (separada): banda -> VWAP -> banda opuesta.
No toca registro de alertas ni simulador principal. Solo medición histórica.
Entrada reversión de banda, FX 13, 06-22 CET, dev>=max(8,5*spread),
stop 1,0*dev entrada, timeout 240, fin_dia confirmado. Una posición por
instrumento ocupada hasta resolver la salida larga (banda opuesta), para
comparar las tres salidas sobre LAS MISMAS entradas (pareado).
Paso VWAP / llegada banda opuesta: por cierre M1 contra niveles móviles.
Si stop y objetivo en misma vela: stop primero (conservador, como Fase 0).
Ops no maduras (datos acaban sin resolver salida larga): fuera de stats.
"""
import json, os, statistics, sys
sys.path.insert(0,"RUTA_LOCAL_ALERTAS_VWAP")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import alertas_vwap_spot as base
from simulador_fase0 import FX, SPREAD_PIPS, percentil

FILES=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","files")

def mediana(x): return round(statistics.median(x),1) if x else None
def media(x): return round(statistics.mean(x),3) if x else None

def stats_salida(ops, clave):
    r=[o[clave]["R"] for o in ops]; t=[o[clave]["minutos"] for o in ops]
    gan=[x for x in r if x>0]; per=[x for x in r if x<=0]
    eq=pico=dd=0.0
    for x in sorted(ops,key=lambda o:o["fecha_hora_cet"]):
        eq+=x[clave]["R"]; pico=max(pico,eq); dd=max(dd,pico-eq)
    return {"n":len(r),"esperanza_R":media(r),"total_R":round(sum(r),2),
      "winrate_%":round(100*len(gan)/len(r),1) if r else None,
      "profit_factor":round(sum(gan)/abs(sum(per)),2) if per and sum(per)!=0 else None,
      "drawdown_R":round(dd,2),"minutos_mediana":mediana(t),"minutos_media":media(t)}

def analizar(inst, velas):
    base.con_vwap(velas); p=base.pip(inst); spread=SPREAD_PIPS[inst]
    ops=[]; abiertas=0; ocupado=-1
    for op in base.detectar(inst,velas):
        revers=(op["nivel"]=="BANDA-1" and op["direccion"]=="COMPRA") or \
               (op["nivel"]=="BANDA+1" and op["direccion"]=="VENTA")
        if not revers: continue
        i=op["_idx"]
        if i<=ocupado: continue
        hora=velas[i]["ts"].astimezone(base.MADRID).hour
        if not (6<=hora<22): continue
        entrada=op["precio"]; signo=1 if op["direccion"]=="COMPRA" else -1
        dev_pips=abs(op["banda_mas1"]-op["vwap"])/p
        if dev_pips<max(8.0,5*spread): continue
        stop_pips=dev_pips; stop=entrada-signo*stop_pips*p
        dia=velas[i]["ts"].astimezone(base.MADRID).date()
        t_vwap=t_banda=None; precio_vwap=precio_banda=None
        mae=0.0; recruza=False; resol=None  # (minutos, precio, motivo) salida larga
        for j in range(i+1,len(velas)):
            v=velas[j]
            if v["ts"].astimezone(base.MADRID).date()!=dia:
                resol=(j-1-i,velas[j-1]["close"],"fin_dia"); break
            minutos=j-i
            adv=-signo*((v["low"] if signo>0 else v["high"])-entrada)/p
            mae=max(mae,adv)
            toca_stop=v["low"]<=stop if signo>0 else v["high"]>=stop
            if toca_stop:
                resol=(minutos,stop,"stop"); break
            if t_vwap is None:
                if (v["close"]>=v["vwap"] if signo>0 else v["close"]<=v["vwap"]):
                    t_vwap,precio_vwap=minutos,v["close"]
            else:
                # Vuelta con sentido: recruza el VWAP y se aleja >=0,5 dev
                # hacia la banda de entrada (un tick de vuelta es ruido).
                dev_v=v["banda_mas1"]-v["vwap"]
                if signo*(v["close"]-v["vwap"]) <= -0.5*dev_v:
                    recruza=True
                if (v["close"]>=v["banda_mas1"] if signo>0 else v["close"]<=v["banda_menos1"]):
                    t_banda,precio_banda=minutos,v["close"]
                    resol=(minutos,v["close"],"banda_opuesta"); break
            if minutos>=240:
                resol=(minutos,v["close"],"timeout"); break
        if resol is None:
            abiertas+=1; ocupado=len(velas); continue
        ocupado=i+resol[0]
        def R(precio): return (signo*(precio-entrada)/p-spread)/stop_pips
        # Salida A: VWAP si llegó antes de resolverse; si no, misma resolución
        if t_vwap is not None:
            sal_a={"R":round(R(precio_vwap),3),"minutos":t_vwap,"motivo":"vwap"}
            sal_c_R=round((0.5*signo*(precio_vwap-entrada)/p+
                           0.5*signo*(resol[1]-entrada)/p-spread)/stop_pips,3)
            sal_c={"R":sal_c_R,"minutos":resol[0],"motivo":"parcial+"+resol[2]}
        else:
            sal_a={"R":round(R(resol[1]),3),"minutos":resol[0],"motivo":resol[2]}
            sal_c=dict(sal_a)
        sal_b={"R":round(R(resol[1]),3),"minutos":resol[0],"motivo":resol[2]}
        rango_pips=signo*(precio_banda-entrada)/p if precio_banda else None
        ops.append({"id":op["id"],"fecha_hora_cet":op["fecha_hora_cet"],
          "instrumento":inst,"nivel":op["nivel"],"direccion":op["direccion"],
          "dev_pips":round(dev_pips,1),"spread_pips":spread,
          "completa":t_banda is not None,"llega_vwap":t_vwap is not None,
          "t_banda_vwap":t_vwap,
          "t_vwap_banda":(t_banda-t_vwap) if t_banda is not None else None,
          "t_total":t_banda,"motivo_largo":resol[2],
          "rango_pips":round(rango_pips,1) if rango_pips else None,
          "rango_dev":round(rango_pips/dev_pips,2) if rango_pips else None,
          "mae_pips":round(mae,1),"mae_dev":round(mae/dev_pips,2),
          "recruza_vwap":recruza,
          "salida_vwap":sal_a,"salida_banda":sal_b,"salida_parcial":sal_c})
    return ops,abiertas

def resumen_divisa(ops):
    n=len(ops); comp=[o for o in ops if o["completa"]]
    llega=[o for o in ops if o["llega_vwap"]]
    return {"n":n,
      "completa_%":round(100*len(comp)/n,1) if n else None,
      "llega_vwap_%":round(100*len(llega)/n,1) if n else None,
      "t_banda_vwap_med":mediana([o["t_banda_vwap"] for o in llega]),
      "t_vwap_banda_med":mediana([o["t_vwap_banda"] for o in comp]),
      "t_total_med":mediana([o["t_total"] for o in comp]),
      "rango_pips_med":mediana([o["rango_pips"] for o in comp]),
      "rango_dev_med":mediana([o["rango_dev"] for o in comp]),
      "mae_pips_med":mediana([o["mae_pips"] for o in ops]),
      "mae_dev_med":mediana([o["mae_dev"] for o in ops]),
      "tras_vwap_no_completa_%":round(100*(len(llega)-len(comp))/len(llega),1) if llega else None,
      "tras_vwap_recruza_%":round(100*sum(o["recruza_vwap"] for o in llega)/len(llega),1) if llega else None,
      "esperanza_banda_R":media([o["salida_banda"]["R"] for o in ops])}

def main():
    path=base.descargar_m1()
    por_inst=base.leer_velas(path)
    todas=[]; abiertas=0; cortes={}
    for inst in FX:
        velas=por_inst.get(inst,[])
        if not velas: continue
        cortes[inst]=velas[-1]["ts"].astimezone(base.MADRID).strftime("%Y-%m-%d %H:%M")
        ops,ab=analizar(inst,list(velas)); todas+=ops; abiertas+=ab
    todas.sort(key=lambda o:o["fecha_hora_cet"])
    comp=[o for o in todas if o["completa"]]
    llega=[o for o in todas if o["llega_vwap"]]
    # Umbrales desde distribución real de completadas
    t_tot=sorted(o["t_total"] for o in comp)
    mae_c=sorted(o["mae_dev"] for o in comp)
    rango_c=sorted(o["rango_dev"] for o in comp)
    umb={"t_A_max_min":round(percentil(t_tot,33)) if t_tot else None,
         "t_B_max_min":round(percentil(t_tot,75)) if t_tot else None,
         "mae_A_max_dev":round(percentil(mae_c,50),2) if mae_c else None,
         "mae_B_max_dev":round(percentil(mae_c,90),2) if mae_c else None,
         "rango_A_min_dev":round(percentil(rango_c,25),2) if rango_c else None}
    def nota(o):
        if o["completa"] and o["t_total"]<=umb["t_A_max_min"] and \
           o["mae_dev"]<=umb["mae_A_max_dev"] and o["rango_dev"]>=umb["rango_A_min_dev"]:
            return "A"
        if o["completa"] and o["t_total"]<=umb["t_B_max_min"] and o["mae_dev"]<=umb["mae_B_max_dev"]:
            return "B"
        if o["completa"] or o["llega_vwap"]: return "B-"
        return "C"
    for o in todas: o["nota_propuesta"]=nota(o)
    notas={k:sum(1 for o in todas if o["nota_propuesta"]==k) for k in ("A","B","B-","C")}
    salidas={nombre:stats_salida(todas,clave) for nombre,clave in
             [("vwap_central","salida_vwap"),("banda_opuesta","salida_banda"),
              ("parcial_mitad","salida_parcial")]}
    por_div={inst:resumen_divisa([o for o in todas if o["instrumento"]==inst]) for inst in FX}
    sal_div={inst:{nombre:stats_salida([o for o in todas if o["instrumento"]==inst],clave)
             for nombre,clave in [("vwap","salida_vwap"),("banda","salida_banda"),
             ("parcial","salida_parcial")]} if any(o["instrumento"]==inst for o in todas) else {}
             for inst in FX}
    informe={"corte_datos_cet":max(cortes.values()),"ventana":"2026-12-13 23:01 a corte (M1 local)",
      "n_entradas_pareadas":len(todas),"abiertas_excluidas":abiertas,
      "global":resumen_divisa(todas),"salidas":salidas,"por_divisa":por_div,
      "salidas_por_divisa":sal_div,"umbrales_calidad":umb,"notas_propuestas":notas,
      "motivos_largo":{m:sum(1 for o in todas if o["motivo_largo"]==m)
                       for m in sorted({o["motivo_largo"] for o in todas})},
      "operaciones":todas}
    os.makedirs(FILES,exist_ok=True)
    with open(os.path.join(FILES,"travesia-banda-a-banda.json"),"w",encoding="utf-8") as f:
        json.dump(informe,f,ensure_ascii=False,indent=1)
    g=informe["global"]
    L=[f"# Travesía banda a banda — medición histórica",
      f"Corte de datos: {informe['corte_datos_cet']} CET (colector parado desde 13:51). "
      f"Ventana M1 ~38 h (desde 2026-12-13 23:01). Entradas pareadas: {len(todas)} "
      f"(+{abiertas} abiertas excluidas). Solo FX 13, 06:00-22:00, reversión de banda, "
      f"stop 1,0×dev, dev≥máx(8 pips,5×spread), timeout 240, spread estimado descontado.",
      "","## Evento travesía completa",
      "Entrada en reversión de una banda → cierre pasa el VWAP → cierre llega a la banda opuesta "
      "(niveles móviles). Una posición por instrumento ocupada hasta resolver la salida larga, "
      "para comparar salidas sobre las mismas entradas.",
      f"- Completa la travesía: **{g['completa_%']} %** ({len(comp)}/{len(todas)}); "
      f"llega al VWAP: {g['llega_vwap_%']} %.",
      f"- Tiempo mediano banda→VWAP {g['t_banda_vwap_med']} min; VWAP→banda opuesta "
      f"{g['t_vwap_banda_med']} min; total {g['t_total_med']} min.",
      f"- Rango mediano de las completadas: {g['rango_pips_med']} pips = {g['rango_dev_med']} desviaciones.",
      f"- MAE mediano (todas): {g['mae_pips_med']} pips = {g['mae_dev_med']} desviaciones.",
      f"- Tras llegar al VWAP: no completa el {g['tras_vwap_no_completa_%']} %; "
      f"se da la vuelta tras el VWAP (recruza y se aleja ≥0,5 dev hacia la banda de entrada) el {g['tras_vwap_recruza_%']} %.",
      f"- Motivos de resolución larga: {informe['motivos_largo']}.",
      "","## Tres salidas, misma entrada y stop","",
      "| Salida | n | Esperanza R | PF | DD R | Winrate | Min. mediana |",
      "|---|---:|---:|---:|---:|---:|---:|"]
    for nombre,s in salidas.items():
        L.append(f"| {nombre} | {s['n']} | {s['esperanza_R']} | {s['profit_factor']} | "
                 f"{s['drawdown_R']} | {s['winrate_%']} % | {s['minutos_mediana']} |")
    L+=["","## Por divisa","",
      "| Divisa | n | Completa % | Llega VWAP % | t banda→VWAP | t VWAP→banda | Rango pips | Rango dev | MAE dev | Tras VWAP no completa % | Esp. banda R |",
      "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for inst in FX:
        d=por_div[inst]
        L.append(f"| {inst} | {d['n']} | {d['completa_%']} | {d['llega_vwap_%']} | "
          f"{d['t_banda_vwap_med']} | {d['t_vwap_banda_med']} | {d['rango_pips_med']} | "
          f"{d['rango_dev_med']} | {d['mae_dev_med']} | {d['tras_vwap_no_completa_%']} | "
          f"{d['esperanza_banda_R']} |")
    L+=["","## Criterio de calidad propuesto (travesía) — NO aplicado aún",
      "Umbrales sacados de la distribución real de completadas de esta muestra "
      "(percentiles), no a ojo. Propuesta a recalibrar con muestra mayor:",
      f"- **A**: completa en ≤{umb['t_A_max_min']} min (p33), MAE ≤{umb['mae_A_max_dev']} dev "
      f"(p50 de completadas), rango ≥{umb['rango_A_min_dev']} dev (p25).",
      f"- **B**: completa en ≤{umb['t_B_max_min']} min (p75) con MAE ≤{umb['mae_B_max_dev']} dev (p90).",
      "- **B-**: completa lenta/sucia o llega al VWAP pero no a la banda opuesta.",
      "- **C**: no llega al VWAP (stop/timeout/fin de día antes).",
      f"- Reparto en esta muestra: {notas}.",
      "No se ha cambiado el registro de alertas ni el simulador principal; "
      "esto es variante 'travesia' separada de medición.",
      "","## Honestidad / limitaciones",
      "- Muestra corta (~38 h, un régimen, divisas correlacionadas): n por divisa pequeño, "
      "cualquier ranking es ruido y hay selección post-hoc si se elige la mejor divisa con estos datos.",
      "- Spread estimado, sin comisión ni deslizamiento; entrada al cierre del cruce aunque la "
      "alerta llega cada 15 min: en real la entrada será peor.",
      "- Bandas móviles: la banda opuesta se aleja si la desviación crece; completar exige más "
      "que 2 desviaciones de la entrada cuando la volatilidad intradía sube.",
      "- DD en R suma operaciones como secuenciales; posiciones simultáneas correlacionadas "
      "hacen el DD en % de capital distinto (no calculado).",
      "- Timeout 240 min heredado de Fase 0: travesías más lentas cuentan como no completadas."]
    with open(os.path.join(FILES,"travesia-banda-a-banda.md"),"w",encoding="utf-8") as f:
        f.write("\n".join(L)+"\n")
    print(json.dumps({k:informe[k] for k in
      ("corte_datos_cet","n_entradas_pareadas","abiertas_excluidas","global",
       "salidas","umbrales_calidad","notas_propuestas","motivos_largo")},
      ensure_ascii=False,indent=1))
    print("POR DIVISA")
    for inst in FX: print(inst,json.dumps(por_div[inst],ensure_ascii=False))

if __name__=="__main__":
    main()
