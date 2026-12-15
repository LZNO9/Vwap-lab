/* VWAP Lab — gráficos canvas propios, sin librerías. */
(function (root) {
  "use strict";
  function setup(canvas) {
    const dpr = window.devicePixelRatio || 1;
    const w = canvas.clientWidth || canvas.parentElement.clientWidth - 40;
    const h = canvas.getAttribute("height") * 1 || 220;
    canvas.width = w * dpr; canvas.height = h * dpr;
    canvas.style.height = h + "px";
    const ctx = canvas.getContext("2d"); ctx.scale(dpr, dpr);
    return { ctx, w, h };
  }
  function bars(canvas, items) {
    const { ctx, w, h } = setup(canvas);
    const max = Math.max(...items.map(i => i.value), 1);
    const pad = 34, bw = (w - pad * 2) / items.length;
    ctx.strokeStyle = "rgba(148,170,205,.18)"; ctx.fillStyle = "#93a3ba"; ctx.font = "12px system-ui";
    for (let g = 0; g <= 4; g++) {
      const y = 14 + (h - 52) * g / 4;
      ctx.beginPath(); ctx.moveTo(pad, y); ctx.lineTo(w - 8, y); ctx.stroke();
      ctx.fillText(Math.round(max * (1 - g / 4)), 2, y + 4);
    }
    items.forEach((it, i) => {
      const bh = (h - 52) * it.value / max, x = pad + i * bw + bw * .18, y = h - 38 - bh;
      const grad = ctx.createLinearGradient(0, y, 0, h - 38);
      grad.addColorStop(0, it.color); grad.addColorStop(1, it.color + "55");
      ctx.fillStyle = grad; ctx.shadowColor = it.color; ctx.shadowBlur = 10;
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(x, y, bw * .64, bh, 6); else ctx.rect(x, y, bw * .64, bh);
      ctx.fill(); ctx.shadowBlur = 0;
      ctx.fillStyle = "#eef2f8"; ctx.textAlign = "center";
      ctx.fillText(it.value, x + bw * .32, y - 6);
      ctx.fillStyle = "#93a3ba"; ctx.fillText(it.label, x + bw * .32, h - 16);
      ctx.textAlign = "left";
    });
  }
  function lines(canvas, series, labels) {
    const { ctx, w, h } = setup(canvas);
    const all = series.flatMap(s => s.values);
    const max = Math.max(...all, 1), pad = 40;
    const X = i => pad + (w - pad - 12) * (labels.length < 2 ? .5 : i / (labels.length - 1));
    const Y = v => 14 + (h - 56) * (1 - v / max);
    ctx.strokeStyle = "rgba(148,170,205,.18)"; ctx.fillStyle = "#93a3ba"; ctx.font = "12px system-ui";
    for (let g = 0; g <= 4; g++) {
      const y = 14 + (h - 56) * g / 4;
      ctx.beginPath(); ctx.moveTo(pad, y); ctx.lineTo(w - 8, y); ctx.stroke();
      ctx.fillText(Math.round(max * (1 - g / 4)), 4, y + 4);
    }
    series.forEach(s => {
      ctx.strokeStyle = s.color; ctx.lineWidth = 2.4; ctx.shadowColor = s.color; ctx.shadowBlur = 8;
      ctx.beginPath();
      s.values.forEach((v, i) => i ? ctx.lineTo(X(i), Y(v)) : ctx.moveTo(X(i), Y(v)));
      ctx.stroke(); ctx.shadowBlur = 0;
      s.values.forEach((v, i) => { ctx.fillStyle = s.color; ctx.beginPath(); ctx.arc(X(i), Y(v), 3, 0, 7); ctx.fill(); });
    });
    ctx.fillStyle = "#93a3ba";
    labels.forEach((l, i) => { if (labels.length <= 14 || i % Math.ceil(labels.length / 10) === 0) ctx.fillText(l.slice(5), X(i) - 14, h - 14); });
    let lx = pad;
    series.forEach(s => {
      ctx.fillStyle = s.color; ctx.fillRect(lx, 0, 14, 4);
      ctx.fillStyle = "#eef2f8"; ctx.fillText(s.label, lx + 18, 6);
      lx += 24 + ctx.measureText(s.label).width + 22;
    });
  }
  root.VwapCharts = { bars, lines };
})(window);
