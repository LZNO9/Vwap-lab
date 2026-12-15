/* VWAP Lab — aplicación. Datos solo en localStorage. */
(function () {
  "use strict";
  const S = window.VwapStats, I = window.VwapImporter, C = window.VwapCharts;
  const KEY = "vwapLabV1";
  let rows = [];
  try { rows = JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { rows = []; }
  const $ = id => document.getElementById(id);
  const fmt = (n, d) => n === null || n === undefined || !isFinite(n) ? "—" : n.toFixed(d === undefined ? 1 : d).replace(".", ",");

  document.querySelectorAll("#nav button").forEach(b => b.addEventListener("click", () => {
    document.querySelectorAll("#nav button").forEach(x => x.classList.toggle("active", x === b));
    document.querySelectorAll(".view").forEach(v => v.classList.toggle("active", v.id === "view-" + b.dataset.view));
    render();
  }));

  function save(status) {
    localStorage.setItem(KEY, JSON.stringify(rows));
    if (status) $("importStatus").textContent = status;
    render();
  }
  async function loadFile(file) {
    try {
      const text = await file.text();
      rows = I.parse(text);
      const s = S.summarize(rows);
      save(`Importados ${s.total} cruces de ${s.instrumentos} instrumentos (${s.desde} → ${s.hasta}). Guardado solo en tu navegador.`);
    } catch (e) { $("importStatus").textContent = "Error: " + e.message; }
  }
  $("fileInput").addEventListener("change", e => { if (e.target.files[0]) loadFile(e.target.files[0]); });
  const dz = $("dropZone");
  ["dragenter", "dragover"].forEach(ev => dz.addEventListener(ev, e => { e.preventDefault(); dz.classList.add("drag"); }));
  ["dragleave", "drop"].forEach(ev => dz.addEventListener(ev, e => { e.preventDefault(); dz.classList.remove("drag"); }));
  dz.addEventListener("drop", e => { const f = e.dataTransfer.files[0]; if (f) loadFile(f); });
  $("btnExample").addEventListener("click", () => {
    rows = I.example();
    save(`Datos de ejemplo cargados: ${rows.length} cruces simulados. Importa tu CSV real cuando quieras.`);
  });
  $("btnClear").addEventListener("click", () => { rows = []; localStorage.removeItem(KEY); save("Datos borrados de este navegador."); });
  $("btnExport").addEventListener("click", () => {
    if (!rows.length) { $("importStatus").textContent = "No hay datos que exportar todavía."; return; }
    const s = S.summarize(rows), f = S.noiseFilter(rows);
    const lines = [
      "# VWAP Lab — resumen", "",
      `Cruces: ${s.total} (${s.desde} → ${s.hasta}) · Instrumentos: ${s.instrumentos}`,
      `Calidad A ${fmt(s.pctA)}% · B ${fmt(s.pctB)}% · C ${fmt(s.pctC)}% · Pendientes ${s.pendiente}`,
      `Minutos medios al VWAP: ${fmt(s.minutosMedios)} (mediana ${fmt(s.minutosMediana)}, n=${s.conMinutos})`, "",
      "## Ranking por instrumento (%A)",
      ...S.rank(rows, r => r.instrumento).map(r => `- ${r.clave}: ${fmt(r.pctA)}% A · ${r.total} cruces`),
      "", "## Mejores combinaciones instrumento+nivel+franja",
      ...f.mejores.map(c => `- ${c.clave}: ${fmt(c.pctA)}% A · ${c.judged} juzgados`),
      "", "## Combinaciones con más ruido",
      ...f.peores.map(c => `- ${c.clave}: ${fmt(c.pctA)}% A · ${c.judged} juzgados`)
    ];
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([lines.join("\n")], { type: "text/markdown" }));
    a.download = "vwap-lab-resumen.md"; a.click(); URL.revokeObjectURL(a.href);
  });

  function table(headers, bodyRows) {
    return `<table><thead><tr>${headers.map(h => `<th>${h}</th>`).join("")}</tr></thead><tbody>${bodyRows.join("")}</tbody></table>`;
  }
  function rankRows(list) {
    return list.map(r => `<tr><td>${r.clave}${r.fiable ? "" : ' <span class="warn-t" title="Muestra pequeña">⚠</span>'}</td><td>${r.total}</td><td class="pos">${fmt(r.pctA)}%</td><td>${fmt(r.pctB)}%</td><td class="neg">${fmt(r.pctC)}%</td><td>${fmt(r.minutosMediana, 0)}</td></tr>`);
  }

  function render() {
    const s = S.summarize(rows);
    $("kpis").innerHTML = [
      ["Cruces", s.total, `${s.instrumentos} instrumentos`, ""],
      ["Calidad A", fmt(s.pctA) + "%", `${s.a} de ${s.judged} juzgados`, s.pctA >= 35 ? "good" : s.pctA >= 25 ? "warn" : "bad"],
      ["Calidad B", fmt(s.pctB) + "%", `${s.b} cruces`, "warn"],
      ["Calidad C", fmt(s.pctC) + "%", `${s.c} cruces`, s.pctC <= 35 ? "good" : "bad"],
      ["Min. medios al VWAP", fmt(s.minutosMedios), `mediana ${fmt(s.minutosMediana, 0)} · n=${s.conMinutos}`, ""],
      ["Pendientes", s.pendiente, "sin veredicto aún", ""]
    ].map(([l, v, sub, cls]) => `<div class="kpi ${cls}"><div class="label">${l}</div><div class="value">${v}</div><div class="sub">${sub}</div></div>`).join("");

    C.bars($("chartQuality"), [
      { label: "A", value: s.a, color: "#00e887" }, { label: "B", value: s.b, color: "#ffb224" },
      { label: "C", value: s.c, color: "#ff3b5c" }, { label: "Pend.", value: s.pendiente, color: "#64748e" }
    ]);
    const lvl = S.rank(rows, r => r.nivel + " " + r.direccion, 1);
    $("levelTable").innerHTML = rows.length ? table(["Nivel · dirección", "Cruces", "%A", "%B", "%C", "Med. min"], rankRows(lvl)) : '<p class="muted">Sin datos.</p>';
    $("instrumentTable").innerHTML = rows.length ? table(["Instrumento", "Cruces", "%A", "%B", "%C", "Med. min"], rankRows(S.rank(rows, r => r.instrumento))) : '<p class="muted">Sin datos.</p>';
    $("levelRankTable").innerHTML = rows.length ? table(["Nivel", "Cruces", "%A", "%B", "%C", "Med. min"], rankRows(S.rank(rows, r => r.nivel, 1))) : '<p class="muted">Sin datos.</p>';

    const hours = S.byHour(rows);
    $("heatmap").innerHTML = hours.map(h => {
      const bg = !h.judged ? "var(--surface2)" :
        h.pctA >= 40 ? `rgba(0,232,135,${.15 + h.pctA / 160})` :
        h.pctA >= 28 ? `rgba(255,178,36,${.12 + h.pctA / 220})` : `rgba(255,59,92,${.14 + (40 - h.pctA) / 160})`;
      const glow = h.judged && h.pctA >= 45 ? "box-shadow:0 0 14px rgba(0,232,135,.45);" : "";
      return `<div class="cell" style="background:${bg};${glow}"><div class="h">${String(h.hora).padStart(2, "0")}:00</div><div>${h.judged ? fmt(h.pctA, 0) + "% A" : "—"}</div><div class="n">${h.total} cruces</div></div>`;
    }).join("");
    $("hourTable").innerHTML = rows.length ? table(["Hora CET", "Cruces", "%A", "%B", "%C", "Med. min"],
      hours.filter(h => h.total).map(h => `<tr><td>${String(h.hora).padStart(2, "0")}:00</td><td>${h.total}</td><td class="pos">${fmt(h.pctA)}%</td><td>${fmt(h.pctB)}%</td><td class="neg">${fmt(h.pctC)}%</td><td>${fmt(h.minutosMediana, 0)}</td></tr>`)) : "";

    const days = S.byDay(rows);
    C.lines($("chartDaily"), [
      { label: "Cruces/día", color: "#22d3ee", values: days.map(d => d.total) },
      { label: "Calidad A/día", color: "#00e887", values: days.map(d => d.a) }
    ], days.map(d => d.dia));
    $("dailyTable").innerHTML = days.length ? table(["Día", "Cruces", "%A", "%B", "%C", "Med. min"],
      days.map(d => `<tr><td>${d.dia}</td><td>${d.total}</td><td class="pos">${fmt(d.pctA)}%</td><td>${fmt(d.pctB)}%</td><td class="neg">${fmt(d.pctC)}%</td><td>${fmt(d.minutosMediana, 0)}</td></tr>`)) : "";

    const f = S.noiseFilter(rows);
    $("filterBox").innerHTML = !rows.length ? '<p class="muted">Sin datos.</p>' :
      !f.combinaciones ? `<p class="muted">Aún no hay combinaciones con ${f.muestraMinima}+ cruces juzgados. Deja que el registro crezca unos días y vuelve.</p>` :
      `<h4 class="pos">Donde se concentra la calidad A</h4>` +
      table(["Combinación", "Cruces", "%A", "%B", "%C", "Med. min"], rankRows(f.mejores)) +
      `<h4 class="neg">Donde manda el ruido</h4>` +
      table(["Combinación", "Cruces", "%A", "%B", "%C", "Med. min"], rankRows(f.peores)) +
      `<p class="muted">Lectura: si filtras tus avisos a las combinaciones de arriba, conservas la mayor parte de la calidad A con muchos menos cruces. Contrástalo unos días antes de cambiar el bucle.</p>`;
  }
  if (rows.length) $("importStatus").textContent = `${rows.length} cruces guardados en este navegador.`;
  render();
})();
