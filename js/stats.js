/* VWAP Lab — estadísticas puras, sin DOM. Testeable con Node. */
(function (root) {
  "use strict";
  function pct(n, d) { return d ? (100 * n / d) : 0; }
  function avg(xs) { return xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : null; }
  function median(xs) {
    if (!xs.length) return null;
    const s = [...xs].sort((a, b) => a - b), m = Math.floor(s.length / 2);
    return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
  }
  function group(rows, keyFn) {
    const map = new Map();
    for (const r of rows) {
      const k = keyFn(r);
      if (!map.has(k)) map.set(k, []);
      map.get(k).push(r);
    }
    return map;
  }
  function summarize(rows) {
    const judged = rows.filter(r => ["A", "B", "C"].includes(r.calidad));
    const byQ = q => rows.filter(r => r.calidad === q).length;
    const mins = rows.map(r => r.minutos).filter(v => v !== null && isFinite(v));
    return {
      total: rows.length, judged: judged.length,
      a: byQ("A"), b: byQ("B"), c: byQ("C"), pendiente: rows.length - judged.length,
      pctA: pct(byQ("A"), judged.length), pctB: pct(byQ("B"), judged.length), pctC: pct(byQ("C"), judged.length),
      minutosMedios: avg(mins), minutosMediana: median(mins), conMinutos: mins.length,
      instrumentos: new Set(rows.map(r => r.instrumento)).size,
      desde: rows.length ? rows.reduce((m, r) => r.fecha < m ? r.fecha : m, rows[0].fecha) : null,
      hasta: rows.length ? rows.reduce((m, r) => r.fecha > m ? r.fecha : m, rows[0].fecha) : null
    };
  }
  function rank(rows, keyFn, minSample) {
    const out = [];
    for (const [k, rs] of group(rows, keyFn)) {
      const s = summarize(rs);
      out.push({ clave: k, ...s, fiable: s.judged >= (minSample || 30) });
    }
    return out.sort((x, y) => (y.pctA - x.pctA) || (y.total - x.total));
  }
  function byHour(rows) {
    const out = [];
    for (let h = 0; h < 24; h++) {
      const rs = rows.filter(r => r.hora === h);
      out.push({ hora: h, ...summarize(rs) });
    }
    return out;
  }
  function byDay(rows) {
    return [...group(rows, r => r.fecha.slice(0, 10)).entries()]
      .map(([dia, rs]) => ({ dia, ...summarize(rs) }))
      .sort((a, b) => a.dia < b.dia ? -1 : 1);
  }
  function franja(h) {
    if (h < 6) return "00–06 noche";
    if (h < 9) return "06–09 apertura Europa";
    if (h < 12) return "09–12 mañana";
    if (h < 15) return "12–15 mediodía";
    if (h < 18) return "15–18 apertura NY";
    if (h < 22) return "18–22 tarde NY";
    return "22–24 cierre";
  }
  /* Filtro de ruido: combinaciones instrumento+nivel+franja con muestra
     mínima, ordenadas por %A. Devuelve también las peores (ruido). */
  function noiseFilter(rows, minSample) {
    const min = minSample || 15;
    const combos = rank(rows, r => r.instrumento + " · " + r.nivel + " · " + franja(r.hora), min)
      .filter(c => c.judged >= min);
    return {
      mejores: combos.slice(0, 10),
      peores: [...combos].sort((a, b) => a.pctA - b.pctA).slice(0, 10),
      combinaciones: combos.length, muestraMinima: min
    };
  }
  const api = { pct, avg, median, summarize, rank, byHour, byDay, franja, noiseFilter };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.VwapStats = api;
})(typeof window !== "undefined" ? window : globalThis);
