function costTitle(isSub) {
  return (isSub ? "Effective cost" : "API cost") + " per " + basis() + " (USD, log scale)";
}

function renderPlot(rows, paretoRows, gridX, gridY, isSub, yMin, yMax, low, high) {
  const chart = document.getElementById("chart");
  if (!window.Plotly) {
    chart.textContent = "Chart unavailable. The value ranking below includes all results.";
    chart.style.height = "auto";
    return;
  }
  chart.style.removeProperty("height");
  if (!chart.classList.contains("js-plotly-plot")) chart.replaceChildren();
  const traces = [
    {
      x: gridX,
      y: gridY,
      mode: "lines",
      line: { color: "#1E293B", width: 2.5 },
      name: byHour ? "Expected score" : "Value fit",
      hoverinfo: "skip",
    },
    {
      x: [...paretoRows.map(r => r.eff_cost), gridX.at(-1)],
      y: [...paretoRows.map(r => r.score), paretoRows.at(-1).score],
      mode: "lines",
      line: { color: "#0F766E", width: 1.8, shape: "hv", dash: "dash" },
      name: `Pareto frontier (${paretoRows.length})`,
      hoverinfo: "skip",
    },
  ];

  for (const pgrp of Object.keys(COLORS)) {
    const sub = rows.filter(r => r.pgrp === pgrp);
    if (!sub.length) continue;
    traces.push({
      x: sub.map(r => r.eff_cost),
      y: sub.map(r => r.score),
      mode: "markers",
      type: "scatter",
      name: pgrp,
      marker: { size: 10, symbol: "circle", color: COLORS[pgrp], line: { color: "#ffffff", width: 1.2 } },
      text: sub.map(r =>
        `<b>${nameOf(r)}</b><br>` +
        `Quality <b>${qualityLabel(r)}</b> · ${escapeHTML(r.provider)}<br>` +
        `${byHour ? "Expected" : "Value"} <b>${fmtScore(byHour ? r.expected : r.value)}</b> · Rank #${r.rank}<br>` +
        `Vs. fit ${fmtSigned(r.sae)} · API share ${fmtShare(r)}<br>` +
        `Cost/${basis()} <b>${priceLabel(r.eff_cost)}</b>` +
        (isSub ? ` (API ${fmtCost(r.api_cost)} / ${r.mult.toFixed(1)}x)` : "") +
        (r.pareto ? "<br><b>★ Pareto efficient</b>" : "")
      ),
      hoverinfo: "text",
    });
  }

  // Spell out sub-dollar ticks. Log-axis minor labels otherwise read "2" and "5".
  const ticks = [];
  const factors = chart.clientWidth < 520 ? [1] : [1, 2, 5];
  for (let p = Math.floor(Math.log10(gridX[0])); p <= Math.ceil(Math.log10(gridX.at(-1))); p++) {
    for (const f of factors) ticks.push(f * 10 ** p);
  }
  if (!ticks.some(x => x >= gridX[0] && x <= gridX.at(-1))) ticks.push(rows[0].eff_cost);
  Plotly.react("chart", traces, {
    shapes: isSub ? [] : [{ type: "rect", xref: "x", yref: "paper", x0: low, x1: high, y0: 0, y1: 1, layer: "below", fillcolor: "#0f766e", opacity: .05, line: { width: 0 } }],
    xaxis: { type: "log", title: costTitle(isSub), gridcolor: "#e2e8f0", tickvals: ticks,
      ticktext: ticks.map(t => "$" + Number(t.toPrecision(4))) },
    yaxis: { title: "Quality", gridcolor: "#e2e8f0", range: [yMin, yMax] },
    margin: { l: 64, r: 24, t: 20, b: 56 },
    legend: { orientation: "h", y: -0.22, x: 0, font: { size: 11 } },
    hovermode: "closest",
    paper_bgcolor: "#ffffff",
    plot_bgcolor: "#ffffff",
  }, { responsive: true, displaylogo: false });
}
