function costTitle(isSub) {
  return (isSub ? "Effective cost" : "API cost") + " per " + basis() + " (USD, log scale)";
}

// Join every label to its own point with a line. A spot is usable only if the label and its
// line stay clear of all other points, labels and lines, so no label can be read as another's.
function frontierLabels(rows, paretoRows, chart, xRange, yRange, margin, theme, family) {
  const width = chart.clientWidth - margin.l - margin.r, height = chart.clientHeight - margin.t - margin.b;
  const px = r => (Math.log10(r.eff_cost) - xRange[0]) / (xRange[1] - xRange[0]) * width;
  const py = r => (yRange[1] - r.score) / (yRange[1] - yRange[0]) * height;
  const small = chart.clientWidth < 520;
  const order = [...new Set([rows[0], paretoRows.at(-1), ...(small ? [] : rows.filter(r => r.pareto))])];
  const pen = document.createElement("canvas").getContext("2d");
  const cross = (o, a, b) => (a[0]-o[0]) * (b[1]-o[1]) - (a[1]-o[1]) * (b[0]-o[0]);
  const meet = ([a, b], [c, d]) => cross(a,b,c) * cross(a,b,d) < 0 && cross(c,d,a) * cross(c,d,b) < 0;
  const edges = ([l, t, r, b]) => [[[l,t],[r,t]], [[r,t],[r,b]], [[r,b],[l,b]], [[l,b],[l,t]]];
  const hits = (line, box) => edges(box).some(edge => meet(line, edge));
  const distance = ([[x1,y1],[x2,y2]], [x,y]) => {
    const t = Math.max(0, Math.min(1, ((x-x1)*(x2-x1) + (y-y1)*(y2-y1)) / ((x2-x1)**2 + (y2-y1)**2)));
    return Math.hypot(x - x1 - t*(x2-x1), y - y1 - t*(y2-y1));
  };
  const placed = [], labels = [], labelled = [];
  for (const r of order) {
    if (labels.length === 8) break;
    // One label per cluster of the same model is enough.
    if (order.indexOf(r) > 1 && labelled.some(o => o.model === r.model && Math.hypot(px(o) - px(r), py(o) - py(r)) < 70)) continue;
    const lead = r === rows[0], text = nameOf(r), h = 18;
    pen.font = `${lead ? 700 : 400} 12px ${family}`;
    const w = pen.measureText(r.model + (r.effort === "unspecified" ? "" : " " + r.effort)).width + 10;
    const x = px(r), y = py(r);
    const others = rows.filter(o => o !== r).map(o => [px(o), py(o), o.rank === 1 ? 12 : 0]);
    let choice = null;
    // The two key labels may sit closer to other points when a small chart is crowded.
    for (const [room, reach] of labels.length < 2 && order.indexOf(r) < 2 ? [[8, 9], [5, 6], [3, 4], [2, 0]] : [[8, 9]]) {
      if (choice) break;
      for (const gap of [14, 22, 32, 44, 58, 76, 98, 124, 155, 190]) for (let step = 0; step < 24; step++) {
        if (!lead && gap > (small ? 32 : 58)) break;
        // Try the open upper left first, then work around the point.
        const angle = -.75 * Math.PI + (step % 2 ? 1 : -1) * Math.ceil(step / 2) * Math.PI / 12;
        const cx = Math.max(w/2, Math.min(width - w/2, x + Math.cos(angle) * (w/2 + gap))), cy = y + Math.sin(angle) * (h/2 + gap);
        const box = [cx - w/2, cy - h/2, cx + w/2, cy + h/2], line = [[x, y], [cx, cy]];
        const away = ([a, b]) => Math.hypot(Math.max(box[0]-a, 0, a-box[2]), Math.max(box[1]-b, 0, b-box[3]));
        // Prefer spots where the label is nearer to its own point than to any other.
        const own = away([x, y]), nearest = Math.min(Infinity, ...others.map(away));
        if (own < (lead ? 15 : 6)) continue;
        const cost = own + step + 3 * Math.max(0, own - nearest);
        if (choice && choice.cost <= cost) continue;
        if (box[0] < 0 || box[2] > width || box[1] < 0 || box[3] > height) continue;
        if (others.some(([a, b, ring]) => a > box[0]-room-ring && a < box[2]+room+ring && b > box[1]-room-ring && b < box[3]+room+ring || distance(line, [a, b]) < reach)) continue;
        if (placed.some(p => box[0] < p.box[2]+4 && box[2] > p.box[0]-4 && box[1] < p.box[3]+3 && box[3] > p.box[1]-3 ||
          meet(line, p.line) || hits(line, p.box) || hits(p.line, box))) continue;
        choice = {box, line, cost, cx, cy};
      }
    }
    if (!choice) continue;
    placed.push(choice);
    labelled.push(r);
    labels.push({
      x: Math.log10(r.eff_cost), y: r.score, text: lead ? "<b>" + text + "</b>" : text,
      ax: choice.cx - x, ay: choice.cy - y, xanchor: "center", yanchor: "middle",
      showarrow: true, arrowhead: 0, arrowwidth: 1, arrowcolor: theme.muted, standoff: lead ? 15 : 7,
      font: { size: 12, color: theme.text }, bgcolor: theme.card, borderpad: 1,
    });
  }
  return labels;
}

function renderLegend(rows, paretoCount) {
  const groups = Object.keys(COLORS).filter(p => rows.some(r => r.pgrp === p));
  $("legend").innerHTML = '<span><i class="ring"></i>Best value</span>' +
    groups.map(p => `<span>${swatch(p)}${escapeHTML(p)}</span>`).join("") +
    `<span><i class="line dashed"></i>Best quality at each price (${paretoCount})</span>` +
    `<span><i class="line"></i>Value line</span>`;
}

function renderPlot(rows, paretoRows, gridX, gridY, isSub, yMin, yMax, low, high) {
  const chart = document.getElementById("chart");
  if (!window.Plotly) {
    chart.textContent = "Chart unavailable. The value ranking below includes all results.";
    chart.style.height = "auto";
    $("legend").innerHTML = "";
    chart.removeAttribute("role");
    chart.removeAttribute("aria-label");
    return;
  }
  chart.style.removeProperty("height");
  if (!chart.classList.contains("js-plotly-plot")) chart.replaceChildren();
  const css = getComputedStyle(document.documentElement);
  const theme = Object.fromEntries(["card", "text", "muted", "border", "accent", "gold", ...Object.keys(COLORS).map(p => "p-" + p)]
    .map(k => [k, css.getPropertyValue("--" + k).trim()]));
  const font = { family: getComputedStyle(document.body).fontFamily, size: 12, color: theme.muted };
  renderLegend(rows, paretoRows.length);
  // Ring the setting named beside the budget slider once someone has set a budget.
  const showBudget = !isSub && budgetTouched && $("budget_task").checked;
  const pick = showBudget ? affordable(rows, $("budgetDollars").valueAsNumber) : null;
  const winner = r => r.rank === 1;
  const traces = [
    {
      x: gridX,
      y: gridY,
      mode: "lines",
      line: { color: theme.muted, width: 1.5 },
      name: "Value line",
      hoverinfo: "skip",
    },
    {
      x: [...paretoRows.map(r => r.eff_cost), gridX.at(-1)],
      y: [...paretoRows.map(r => r.score), paretoRows.at(-1).score],
      mode: "lines",
      line: { color: theme.text, width: 2, shape: "hv", dash: "dash" },
      name: "Best quality at each price",
      hoverinfo: "skip",
    },
  ];

  // Draw the winner last so no neighbor can cover it.
  for (const pgrp of [...Object.keys(COLORS)].sort((a,b) => (a === rows[0].pgrp) - (b === rows[0].pgrp))) {
    const sub = rows.filter(r => r.pgrp === pgrp).reverse();
    if (!sub.length) continue;
    traces.push({
      x: sub.map(r => r.eff_cost),
      y: sub.map(r => r.score),
      mode: "markers",
      type: "scatter",
      name: pgrp,
      marker: {
        size: sub.map(r => winner(r) ? 15 : r === pick ? 16 : r.pareto ? 12 : 8), symbol: SHAPES[pgrp][0], color: theme["p-" + pgrp],
        opacity: 1,
        line: { color: sub.map(r => r === pick && !winner(r) ? theme.accent : theme.card), width: sub.map(r => r === pick && !winner(r) ? 3 : pgrp === "Other" ? 2 : 1) },
      },
      text: sub.map(r =>
        `<b>${nameOf(r)}</b><br>` +
        `Quality ${fmtScore(r.score)}${r.source ? " (" + r.source.toLowerCase() + ")" : ""}<br>` +
        `${fmtPrice(r.eff_cost)} per ${basis()}<br>` +
        `Value rank ${r.rank} of ${rows.length}`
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

  const xRange = [Math.log10(gridX[0]), Math.log10(gridX.at(-1))];
  const margin = { l: 52, r: 12, t: 24, b: 48 };
  const annotations = frontierLabels(rows, paretoRows, chart, xRange, [yMin, yMax], margin, theme, font.family);
  const best = paretoRows.at(-1), leader = rows[0];
  const plain = r => r.model + (r.effort === "unspecified" ? "" : " " + r.effort);
  chart.setAttribute("role", "img");
  chart.setAttribute("aria-label", `Scatter chart of quality against ${costTitle(isSub)} for ${rows.length} settings. ` +
    `${plain(leader)} leads on value with quality ${fmtScore(leader.score)} at ${fmtPrice(leader.eff_cost)}. ` +
    `${plain(best)} has the highest quality, ${fmtScore(best.score)} at ${fmtPrice(best.eff_cost)}. ` +
    "The ranking on this page lists every setting.");
  // Leave swipes to the page on touch screens. Dragging still zooms with a mouse.
  const touch = window.matchMedia("(pointer: coarse)").matches || narrow.matches;
  const shapes = [];
  if (!isSub) {
    shapes.push({ type: "rect", xref: "x", yref: "paper", x0: low, x1: high, y0: 0, y1: 1, layer: "below", fillcolor: theme.muted, opacity: .07, line: { width: 0 } });
    const cap = $("budgetDollars").valueAsNumber;
    if (showBudget && cap >= gridX[0] && cap <= gridX.at(-1)) {
      shapes.push({ type: "line", xref: "x", yref: "paper", x0: cap, x1: cap, y0: 0, y1: 1, layer: "above", opacity: .7, line: { color: theme.accent, width: 2 } });
      annotations.push({ x: Math.log10(cap), y: 1, yref: "paper", yanchor: "bottom", showarrow: false,
        text: fmtPrice(cap) + " budget", font: { size: 12, color: theme.accent } });
    }
  }
  // Ring the winner outside its marker, so the gold shows against every provider color.
  for (const r of rows.filter(winner))
    // A path keeps its left half. Plotly drops negative pixel offsets from a circle on a log axis.
    shapes.push({ type: "path", xsizemode: "pixel", ysizemode: "pixel", xanchor: r.eff_cost, yanchor: r.score,
      path: "M0,-13C7.2,-13 13,-7.2 13,0C13,7.2 7.2,13 0,13C-7.2,13 -13,7.2 -13,0C-13,-7.2 -7.2,-13 0,-13Z", layer: "above", line: { color: theme.gold, width: 3 } });
  Plotly.react("chart", traces, {
    shapes, annotations, font, margin,
    dragmode: touch ? false : "zoom",
    xaxis: { type: "log", fixedrange: touch, title: costTitle(isSub), gridcolor: theme.border, range: xRange, tickvals: ticks,
      ticktext: ticks.map(t => t >= .1 && t < 1 ? fmtPrice(t) : "$" + Number(t.toPrecision(4))) },
    yaxis: { title: "Quality", fixedrange: touch, gridcolor: theme.border, zerolinecolor: theme.border, range: [yMin, yMax] },
    showlegend: false,
    hovermode: "closest",
    hoverlabel: { bgcolor: theme.card, bordercolor: theme.border, font: { ...font, color: theme.text } },
    paper_bgcolor: theme.card,
    plot_bgcolor: theme.card,
  }, { responsive: true, displayModeBar: false });
}
