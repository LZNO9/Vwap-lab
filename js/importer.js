/* VWAP Lab — importador CSV del registro de cruces.
   Formato real: id,fecha_hora_cet,instrumento,nivel,direccion,precio,
   vwap,banda_mas1,banda_menos1,minutos_al_vwap,mfe_pips,mae_pips,calidad
   Acepta variantes ES/EN y separador , o ; */
(function (root) {
  "use strict";
  const ALIASES = {
    fecha: ["fecha_hora_cet", "fecha_hora", "fecha", "datetime", "date", "time", "timestamp", "hora"],
    instrumento: ["instrumento", "instrument", "symbol", "simbolo", "par", "activo"],
    nivel: ["nivel", "level", "banda", "band"],
    direccion: ["direccion", "direction", "sentido", "side", "tipo"],
    precio: ["precio", "price", "close", "cierre"],
    vwap: ["vwap"],
    bandaMas: ["banda_mas1", "banda_mas_1", "banda+1", "upper", "band_upper"],
    bandaMenos: ["banda_menos1", "banda_menos_1", "banda-1", "lower", "band_lower"],
    minutos: ["minutos_al_vwap", "minutos", "minutes_to_vwap", "min_vwap"],
    mfe: ["mfe_pips", "mfe"], mae: ["mae_pips", "mae"],
    calidad: ["calidad", "quality", "grade", "nota"]
  };
  function splitCsv(text) {
    const first = text.split(/\r?\n/, 1)[0] || "";
    const sep = (first.split(";").length > first.split(",").length) ? ";" : ",";
    const rows = [];
    let row = [], field = "", inQ = false;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      if (inQ) {
        if (ch === '"') { if (text[i + 1] === '"') { field += '"'; i++; } else inQ = false; }
        else field += ch;
      } else if (ch === '"') inQ = true;
      else if (ch === sep) { row.push(field); field = ""; }
      else if (ch === "\n" || ch === "\r") {
        if (ch === "\r" && text[i + 1] === "\n") i++;
        row.push(field); field = "";
        if (row.some(c => c.trim() !== "")) rows.push(row);
        row = [];
      } else field += ch;
    }
    row.push(field);
    if (row.some(c => c.trim() !== "")) rows.push(row);
    return rows;
  }
  function num(v) {
    if (v === undefined || v === null || String(v).trim() === "") return null;
    const n = parseFloat(String(v).replace(/\s/g, "").replace(",", "."));
    return isFinite(n) ? n : null;
  }
  function normNivel(v) {
    const s = String(v || "").toUpperCase().replace(/\s/g, "");
    if (s.includes("VWAP") || s === "CENTRAL") return "VWAP";
    if (s.includes("+1") || s.includes("MAS") || s.includes("UPPER") || s.includes("ALTA")) return "BANDA+1";
    if (s.includes("-1") || s.includes("MENOS") || s.includes("LOWER") || s.includes("BAJA")) return "BANDA-1";
    return s || "VWAP";
  }
  function normDireccion(v) {
    const s = String(v || "").toUpperCase();
    if (s.includes("VENTA") || s.includes("SELL") || s.includes("SHORT")) return "VENTA";
    return "COMPRA";
  }
  function parse(text) {
    const table = splitCsv(text.replace(/^\uFEFF/, ""));
    if (table.length < 2) throw new Error("El CSV no tiene filas de datos.");
    const header = table[0].map(h => h.trim().toLowerCase());
    const col = {};
    for (const [field, names] of Object.entries(ALIASES)) {
      col[field] = header.findIndex(h => names.includes(h));
    }
    if (col.fecha < 0 || col.instrumento < 0) {
      throw new Error("No reconozco las columnas de fecha e instrumento. Cabecera: " + table[0].join(", "));
    }
    const rows = [], seen = new Set();
    for (const cells of table.slice(1)) {
      const get = f => col[f] >= 0 ? (cells[col[f]] || "").trim() : "";
      const fechaRaw = get("fecha").replace("T", " ").slice(0, 16);
      const m = fechaRaw.match(/(\d{4})-(\d{2})-(\d{2})[ ](\d{1,2}):(\d{2})/);
      if (!m) continue;
      const fecha = `${m[1]}-${m[2]}-${m[3]} ${m[4].padStart(2, "0")}:${m[5]}`;
      const r = {
        fecha, hora: parseInt(m[4], 10),
        instrumento: get("instrumento").toUpperCase(),
        nivel: normNivel(get("nivel")),
        direccion: normDireccion(get("direccion")),
        precio: num(get("precio")), vwap: num(get("vwap")),
        bandaMas: num(get("bandaMas")), bandaMenos: num(get("bandaMenos")),
        minutos: num(get("minutos")), mfe: num(get("mfe")), mae: num(get("mae")),
        calidad: (get("calidad") || "PENDIENTE").toUpperCase()
      };
      const key = [r.fecha, r.instrumento, r.nivel, r.direccion].join("|");
      if (seen.has(key)) continue;
      seen.add(key); rows.push(r);
    }
    if (!rows.length) throw new Error("No se pudo leer ningún cruce válido del CSV.");
    return rows.sort((a, b) => a.fecha < b.fecha ? -1 : 1);
  }
  /* Datos de ejemplo con la misma forma que el registro real. */
  function example() {
    const inst = ["EUR/USD", "GBP/USD", "USD/JPY", "XAU/USD", "GBP/JPY", "AUD/USD", "SP500", "NQ"];
    const niveles = ["VWAP", "BANDA+1", "BANDA-1"];
    let seed = 42; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
    const rows = [];
    for (let d = 0; d < 14; d++) {
      const day = new Date(2026, 11, 1 + d);
      if ([0, 6].includes(day.getDay())) continue;
      const fechaDia = day.toISOString().slice(0, 10);
      const n = 40 + Math.floor(rnd() * 50);
      for (let i = 0; i < n; i++) {
        const hora = 6 + Math.floor(rnd() * 16), min = Math.floor(rnd() * 60);
        const nivel = niveles[Math.floor(rnd() * 3)];
        const buenaHora = hora >= 9 && hora < 12 || hora >= 15 && hora < 18;
        const pA = (nivel === "VWAP" ? .25 : .38) + (buenaHora ? .18 : 0);
        const u = rnd();
        const calidad = u < pA ? "A" : u < pA + .32 ? "B" : "C";
        rows.push({
          fecha: `${fechaDia} ${String(hora).padStart(2, "0")}:${String(min).padStart(2, "0")}`,
          hora, instrumento: inst[Math.floor(rnd() * inst.length)], nivel,
          direccion: rnd() < .5 ? "COMPRA" : "VENTA",
          precio: null, vwap: null, bandaMas: null, bandaMenos: null,
          minutos: nivel === "VWAP" ? null : Math.round(calidad === "A" ? 2 + rnd() * 10 : calidad === "B" ? 12 + rnd() * 25 : 35 + rnd() * 60),
          mfe: null, mae: null, calidad
        });
      }
    }
    return rows.sort((a, b) => a.fecha < b.fecha ? -1 : 1);
  }
  const api = { parse, example, splitCsv };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.VwapImporter = api;
})(typeof window !== "undefined" ? window : globalThis);
