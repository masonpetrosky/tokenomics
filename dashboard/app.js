const market = JSON.parse(document.getElementById("market-data").textContent);
const {colors: COLORS, tiers: TIER_PRESETS, efforts: EFFORT_ORDER,

  defaultTier, planNotes} = market;
let byHour = false;
const basis = () => byHour ? "hour" : "task";
const metric = r => byHour ? r.sae : r.value;
const showMetric = r => byHour ? fmtSigned(r.sae) : fmtScore(r.value);
const SLIDER_KEYS = Object.keys(TIER_PRESETS[defaultTier]);
const DEFAULT_SORT_DIR = {
  rank: "asc",
  model: "asc",
  provider: "asc",
  share: "desc",
  effort: "desc",
  eff_cost: "asc",
  hourly: "asc",
  duration: "desc",
  score: "desc",
  value: "desc",
  sae: "desc",
  pareto: "desc",
};

let currentMode = "api";
let currentRows = [];
let sortKey = "rank";
let sortDir = "asc";

function getSliderSubs() {
  const out = { other: 1.0 };
  SLIDER_KEYS.forEach(k => {
    out[k] = parseFloat(document.getElementById("sl_" + k).value);
  });
  return out;
}

function setSliders(preset) {
  Object.entries(preset).forEach(([k, v]) => {
    const el = document.getElementById("sl_" + k);
    if (el) {
      el.value = v;
      document.getElementById("val_" + k).textContent = v.toFixed(1) + "x";
    }
  });
}

const $ = id => document.getElementById(id);
const fmtScore = x => x.toFixed(2);
const fmtShare = r => (100*r.share).toFixed(2) + "%";
// Compare raw labels. Encode only when interpolating them into HTML.
const entities = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
const escapeHTML = value => value.replace(/[&<>"']/g, ch => entities[ch]);
const nameOf = r => escapeHTML(r.model) + (r.effort === "unspecified" ? "" : " " + effortLabel(r.effort));
const effortLabel = e => e === "xhigh" ? "xHigh" : escapeHTML(e.charAt(0).toUpperCase() + e.slice(1));
const extraTag = r => r.extra && currentMode !== "api" ? ' <span class="star-note">*</span>' : "";


function updateBudget() {
  const cap = Number($("budgetCap").value) / 100;
  const best = currentRows.filter(r => r.api_cost <= cap)
    .sort((a,b) => b.score-a.score || a.api_cost-b.api_cost)[0];
  $("budgetAmount").textContent = "$" + cap.toFixed(2);
  $("budgetCap").setAttribute("aria-valuetext", "$" + cap.toFixed(2) + " per " + basis());
  $("budgetResult").innerHTML = best
    ? "Best quality · " + nameOf(best) + " · " + qualityLabel(best) + " at " + fmtCost(best.api_cost)
    : "No selected setting fits this budget";
}

function renderEfforts(rows) {
  const models = new Map();
  for (const r of rows) {
    if (!models.has(r.model)) models.set(r.model, new Map());
    models.get(r.model).set(r.effort, r);
  }
  const choices = [...models].filter(([,efforts]) => efforts.size > 1);
  $("effortPanel").classList.toggle("hidden", !choices.length);
  const cols = [...new Set(choices.flatMap(([,efforts]) => [...efforts.keys()]))]
    .sort((a,b) => effortRank(a)-effortRank(b));
  const table = $("effortTable");
  table.style.setProperty("--columns", Math.max(1,cols.length));
  table.innerHTML = '<thead><tr><th>Model</th>' + cols.map(c => '<th class="num">' +
    effortLabel(c) + '</th>').join("") + '</tr></thead><tbody>' +
    choices.map(([model, efforts]) => {
      const max = Math.max(...[...efforts.values()].map(metric));
      return '<tr><th scope="row">' + escapeHTML(model) + '</th>' + cols.map(c => {
        const r = efforts.get(c);
        if (!r) return '<td class="num muted">—</td>';
        const label = showMetric(r) + extraTag(r);
        return '<td class="num">' + (metric(r) === max ? '<b class="badge b-par">' +
          label + '</b>' : label) + '</td>';
      }).join("") + '</tr>';
    }).join("") + '</tbody>';
}

const sourceLabel = r => r.source ? r.source + (r.preliminary ? " · preliminary" : "") : "";
const qualityLabel = r => fmtScore(r.score) + (r.source ? " · " + sourceLabel(r) : "");

function recompute() {
  const arena = $("scoreSource").value === "arena";
  const source = arena ? market.arena : market;
  $("costBasis").querySelector('[value="hour"]').disabled = !source.hourly;
  if (!source.hourly) $("costBasis").value = "task";
  const changed = byHour !== ($("costBasis").value === "hour");
  byHour = $("costBasis").value === "hour";
  const {yMin, yMax} = source;
  const records = byHour ? hourlyRecords(source.records) : source.records;
  const {low, high} = byHour ? source.hourly : market;
  const {slope, intercept: apiIntercept} = byHour ? source.hourly : source;
  const cap = $("budgetCap");
  cap.min = byHour ? Math.min(low * 100, ...records.map(r => Math.floor(r.api_cost * 100))) : low * 100;
  cap.max = high * 100;
  if (changed) cap.value = byHour ? 1000 : 100;
  cap.setAttribute("aria-label", "API budget in cents per " + basis());
  document.querySelectorAll(".basis").forEach(el => el.textContent = basis());
  document.querySelectorAll(".fit-range").forEach(el =>
    el.textContent = "$" + low.toFixed(2) + "–$" + high + " per " + basis());
  $("topTitle").textContent = byHour ? "Most above expected" : "Best value";
  $("providerTitle").textContent = byHour ? "Highest mean vs. fit" : "Highest mean value";
  $("rankTitle").textContent = byHour ? "Score above expected · hourly ranking" : "Value ranking";
  $("effortMetric").textContent = byHour ? "score above expected" : "value";
  const modelCount = new Set(records.map(r => r.model)).size;
  $("coverage").textContent = records.length + " settings across " + modelCount + " models";
  $("aaIntro").hidden = arena;
  $("arenaIntro").hidden = !arena;
  if (arena) $("arenaIntro").textContent = "Agent Arena scores from " + market.arena.date + ".";
  $("sourceNote").textContent = arena
    ? ["Measured", "Interpolated", "Extrapolated"].map(s =>
        records.filter(r => r.source === s).length + " " + s.toLowerCase()).join(" · ") + (byHour ? " · Coding agent rates" : " · AA task prices")
    : "Nine benchmarks weighted by mean task cost";
  if (byHour) $("sourceNote").textContent += " · " + records.length + " of " +
    source.records.length + " settings with agent timing";
  document.querySelectorAll(".rate").forEach(el => el.textContent = slope.toFixed(2));
  const extras = records.filter(r => r.extra).length;
  $("extraCount").textContent = extras;
  const active = new Set(Array.from(document.querySelectorAll(".prov-chk:checked")).map(c => c.value));
  const isSub = currentMode.startsWith("sub");
  const extra = $("extraPlans").checked;
  $("otherProvWrap").classList.toggle("hidden", isSub && !records.some(r => r.plan && r.pgrp === "Other"));
  $("tierNote").textContent = planNotes[currentMode] || "";
  $("extraWrap").classList.toggle("hidden", !isSub || !extras);
  $("planNote").classList.toggle("hidden", !isSub);
  $("budgetPanel").classList.toggle("hidden", isSub);
  $("plotNote").textContent = isSub
    ? "The plan line keeps the API rate of " + slope.toFixed(2) + " points per doubling. Effective cost assumes full use of the plan."
    : "The shaded area is the $" + low.toFixed(2) + "–$" + high + " fitting range. Steps show the best quality affordable from the selected providers. API shares use the full market.";
  const subs = getSliderSubs();
  const {rows, efficient, paretoRows, intercept} =
    rankMarket(records, active, isSub, extra, subs, slope, apiIntercept);
  $("fitExplanation").textContent = byHour
    ? (rows.length ? "Expected score = " + fmtScore(intercept) + " + " + fmtScore(slope) +
      " × log₂($/hour). " : "") + "Ranked by score minus expected score, highest first."
    : "Value subtracts " + fmtScore(slope) + " points per cost doubling relative to $1. Vs. fit shows the margin over the line.";
  $("plotNote").classList.toggle("hidden", !window.Plotly || !rows.length);
  if (!rows.length) {
    currentRows = [];
    ["kpiTopModel","kpiScore","kpiPareto","kpiProv","kpiCountSub","kpiScoreSub","kpiProvSub"]
      .forEach(id => $(id).textContent = "—");
    $("kpiTopSub").textContent = "No matching settings";
    if (window.Plotly) Plotly.purge("chart");
    $("chart").textContent = document.querySelector(".prov-chk:checked:not(.hidden *)")
      ? "No matching settings" : "No providers selected";
    renderTable();
    updateBudget();
    renderEfforts(rows);
    return;
  }

  currentRows = rows;
  const minC = Math.min(...rows.map(r => r.eff_cost), isSub ? Infinity : low) * .8;
  const maxC = Math.max(...rows.map(r => r.eff_cost), isSub ? 0 : high) * 1.25;
  const gridX = Array.from({length:111}, (_,i) => minC * (maxC/minC) ** (i/110));
  const gridY = gridX.map(c => intercept + slope*Math.log2(c));

  const top = rows[0], best = paretoRows.at(-1);
  $("kpiTopModel").innerHTML = nameOf(top) + extraTag(top);
  $("kpiTopSub").textContent = showMetric(top) + (byHour ? " vs. fit · " : " value · ") + fmtCost(top.eff_cost) + " per " + basis();
  $("kpiScore").textContent = fmtScore(best.score);
  $("kpiScoreSub").innerHTML = nameOf(best) + extraTag(best) + " · " + fmtCost(best.eff_cost);
  $("kpiPareto").textContent = efficient.length + " of " + rows.length;
  $("kpiCountSub").textContent = "No cheaper setting scores as high";
  const providers = new Map();
  for (const r of rows) {
    if (!providers.has(r.provider)) providers.set(r.provider, []);
    providers.get(r.provider).push(metric(r));
  }
  const [provider, mean, n] = [...providers].map(([p,vals]) =>
    [p,vals.reduce((a,b)=>a+b,0)/vals.length,vals.length]).sort((a,b)=>b[1]-a[1])[0];
  $("kpiProv").textContent = provider;
  $("kpiProvSub").textContent = fmtScore(mean) + " across " + n + (n===1 ? " setting" : " settings");
  updateBudget();
  renderEfforts(rows);
  renderTable();
  renderPlot(rows,paretoRows,gridX,gridY,isSub,yMin,yMax,low,high);
}

function fmtCost(c) {
  return "$" + c.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: c < 0.10 ? 4 : c < 1 ? 3 : 2 });
}
