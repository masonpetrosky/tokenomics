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
  const cap = $("budgetDollars").valueAsNumber;
  if (!Number.isFinite(cap) || cap < 0) {
    $("budgetResult").textContent = "Enter a nonnegative dollar amount.";
    return;
  }
  const slider = $("budgetCap");
  slider.max = Math.max(Number(slider.dataset.limit), Math.ceil(cap * 100));
  slider.value = Math.round(cap * 100);
  const best = currentRows.filter(r => r.api_cost <= cap)
    .sort((a,b) => b.score-a.score || a.api_cost-b.api_cost)[0];
  $("budgetAmount").textContent = "$" + cap.toFixed(2);
  $("budgetCap").setAttribute("aria-valuetext", "$" + (Number(slider.value)/100).toFixed(2) + " per " + basis());
  $("budgetResult").innerHTML = best
    ? "Best quality · " + nameOf(best) + " · " + qualityLabel(best) + " at " + priceLabel(best.api_cost)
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

const sourceLabel = r => [r.source, r.preliminary && "preliminary", r.interval].filter(Boolean).join(" · ");
const qualityLabel = r => fmtScore(r.score) + (r.source ? " · " + sourceLabel(r) : "");

function renderHorizons(source) {
  const settings = new Map(source.records.map(r => [r.id, r]));
  const items = source.horizons.map(h => {
    const winners = h.winners.map(id => nameOf(settings.get(id))).join(" / ");
    return `<li><b>$${h.low}–$${h.high}/h</b> · ${winners} · ${fmtScore(h.slope)} points per doubling · ${(100*h.plateau).toFixed(1)}% at maximum quality</li>`;
  });
  $("horizonResults").innerHTML = `<p>Full matched API market before provider filters. The highest score is affordable at ${fmtCost(source.horizons[0].last)}/h. Higher budgets add no quality. Percentages show the share of served log budgets at this maximum.</p><ul>${items.join("")}</ul>`;
}

function renderChecks(source, isSub) {
  const showAttempts = byHour && !isSub;
  $("productivity").classList.toggle("hidden", !showAttempts);
  if (showAttempts) {
    const timed = source.records.filter(r => r.hourRank).sort((a,b) => a.hourRank - b.hourRank);
    $("agentRanks").innerHTML = timed.map(r =>
      `<tr><td>${nameOf(r)}</td><td>${fmtCost(r.usage.taskUSD)}</td><td>${(3600/r.usage.seconds).toFixed(2)}</td><td>${r.codingRank ?? "—"}</td><td>${r.hourRank}</td></tr>`).join("");
  }
  $("transferChecks").classList.toggle("hidden", isSub || !source.checks);
  if (isSub || !source.checks) return;
  const {errors,trials} = source.checks;
  const names = new Map(source.records.map(r => [r.id, nameOf(r)]));
  const contrasts = errors.map(e => escapeHTML(e.model) + " " + e.error.toFixed(2)).join(" · ");
  const results = trials.filter(t => t.basis === basis()).map(t =>
    `<li>${escapeHTML(t.label)} · <b>${names.get(t.ids[0])}</b>${t.lead == null ? "" : " leads " + names.get(t.ids[1]) + " by " + t.lead.toFixed(2)}</li>`);
  $("transferResults").innerHTML = `<p>${errors.length ? errors.length + " held-out release contrasts. Absolute errors in Arena points · " + contrasts + "." : "Held-out error unavailable with one paired release."} Each check predicts the difference between the outer efforts using other releases. These examples do not establish population accuracy.</p>
    <p>Full API market per ${basis()}. Each trial applies one slope to all extrapolations and refits the price penalty. The nearest-anchor stress test assumes no gain beyond the measured range.</p><ul>${results.join("")}</ul>`;
}

function renderStress(rows, trials = []) {
  $("stressPanel").classList.toggle("hidden", !rows.length || !trials.length);
  if (!rows.length || !trials.length) return;
  const leaders = new Set(rows.filter(r => r.rank === 1).map(r => r.id));
  const changes = [];
  for (const trial of trials) {
    let best = -Infinity, next = -Infinity, winners = [];
    for (const r of rows) {
      const score = trial.scores?.[r.id] ?? r.score;
      const cost = r.eff_cost * (trial.id === r.id ? trial.factor : 1);
      const value = score - trial.slope * Math.log2(cost);
      if (value > best) {
        next = best;
        best = value;
        winners = [r];
      } else if (value === best) {
        winners.push(r);
        next = best;
      } else next = Math.max(next, value);
    }
    if (winners.length !== leaders.size || winners.some(r => !leaders.has(r.id))) {
      changes.push(`<tr><td>${escapeHTML(trial.label)}</td><td>${winners.map(nameOf).join(" / ")}</td><td>${fmtScore(best-next)}</td></tr>`);
    }
  }
  $("stressSummary").textContent = "Leader changes in " + changes.length + " of " + trials.length + " single-input stress tests";
  $("stressResults").innerHTML = changes.length ? "<table><thead><tr><th>Changed input</th><th>New leader</th><th>Lead</th></tr></thead><tbody>" + changes.join("") + "</tbody></table>" : "The same leader held in every trial.";
}

function decisionNote(rows, slope, isSub, subs) {
  const top = rows[0];
  const notes = [];
  if (byHour) notes.push((3600/top.usage.seconds).toFixed(2) + " attempts/h · " + fmtCost(top.taskCost/top.mult) + " per coding attempt");
  if (isSub) {
    if (top.fees[currentMode] == null) notes.push("Separate API billing");
    else {
      const changed = subs[top.family] !== TIER_PRESETS[currentMode][top.family];
      notes.push((changed ? "Custom allowance" : escapeHTML(top.allowanceSource[currentMode])) + " · " + top.mult.toFixed(1) + "×");
      const cross = planCrossover(rows, slope, currentMode);
      if (cross) notes.push("Ties " + nameOf(cross.rival) + " at " + cross.threshold.toFixed(2) + "× with other groups fixed.");
    }
  }
  if (top.source && top.source !== "Measured") {
    const observed = rows.find(r => r.source === "Measured");
    if (top.anchorGap) notes.push(top.anchorGap.toFixed(2) + " AA points from the nearest measurement.");
    if (observed) notes.push("Best measured here · " + nameOf(observed) + (observed.preliminary ? " (preliminary)" : ""));
  }
  return notes.join("<br>");
}

function recompute() {
  const selection = $("scoreSource").value;
  const arena = selection !== "aa";
  const source = arena ? market[selection] : market;
  $("costBasis").querySelector('[value="hour"]').disabled = !source.hourly;
  if (!source.hourly) $("costBasis").value = "task";
  const changed = byHour !== ($("costBasis").value === "hour");
  byHour = $("costBasis").value === "hour";
  const {yMin, yMax} = source;
  const records = byHour ? hourlyRecords(source.records) : source.records;
  const {low, high} = byHour ? source.hourly : market;
  const {slope, intercept: apiIntercept} = byHour ? source.hourly : source;
  const cap = $("budgetCap");
  cap.dataset.limit = Math.max(high * 100, ...records.map(r => Math.ceil(r.api_cost * 100)));
  if (changed) $("budgetDollars").value = byHour ? 10 : 1;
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
  if (arena) $("arenaIntro").textContent = "Agent Arena scores from " + source.date + ".";
  $("sourceNote").textContent = arena
    ? ["Measured", "Interpolated", "Extrapolated"].map(s =>
        records.filter(r => r.source === s).length + " " + s.toLowerCase()).join(" · ") + (byHour ? " · Coding agent rates" : " · AA task prices")
    : "Nine benchmarks weighted by mean task cost";
  if (selection === "arena" && records.some(r => r.source === "Extrapolated")) {
    $("sourceNote").textContent += " · Extrapolation calibrated on " + source.calibratorCount + " releases · " + source.calibrators;
  }
  if (byHour) $("sourceNote").textContent += " · " + records.length + " of " +
    source.records.length + " settings with agent timing";
  if (!source.hourly) $("sourceNote").textContent += " · No hourly fit available below $100/h";
  document.querySelectorAll(".rate").forEach(el => el.textContent = slope.toFixed(2));
  const extras = records.filter(r => r.extra).length;
  $("extraCount").textContent = extras;
  const active = new Set(Array.from(document.querySelectorAll(".prov-chk:checked")).map(c => c.value));
  const isSub = currentMode.startsWith("sub");
  const extra = $("extraPlans").checked;
  $("otherProvWrap").classList.toggle("hidden", isSub && !records.some(r => r.plan && r.pgrp === "Other"));
  $("resetBtn").textContent = isSub ? "Reset this tier" : "Reset API view";
  $("hourStability").classList.toggle("hidden", isSub || !byHour);
  if (byHour && !isSub) renderHorizons(source);
  renderChecks(source, isSub);
  if (isSub) {
    const eligible = new Set(market.records.filter(r => r.plan && r.fees[currentMode] != null).map(r => r.family));
    for (const key of SLIDER_KEYS) {
      const slider = $("sl_" + key);
      slider.disabled = !eligible.has(key);
      slider.closest(".slider-item").classList.toggle("hidden", slider.disabled);
    }
  }
  $("tierNote").textContent = planNotes[currentMode] || "";
  $("extraWrap").classList.toggle("hidden", !isSub || !extras);
  if ($("stability")) $("stability").classList.toggle("hidden", isSub || arena || byHour);
  $("planNote").classList.toggle("hidden", !isSub);
  $("budgetPanel").classList.toggle("hidden", isSub);
  $("plotNote").textContent = isSub
    ? "The plan line keeps the API rate of " + slope.toFixed(2) + " points per doubling. Effective cost assumes full use of the plan."
    : "The shaded area is the $" + low.toFixed(2) + "–$" + high + " fitting range. Steps show the best quality affordable from the selected providers. API shares use the full market.";
  const subs = getSliderSubs();
  const {rows, efficient, paretoRows, intercept} =
    rankMarket(records, active, isSub, extra, subs, slope, apiIntercept, currentMode);
  renderStress(rows, source.stress[basis()]);
  $("fitExplanation").textContent = byHour
    ? (rows.length ? "Expected score = " + fmtScore(intercept) + " + " + fmtScore(slope) +
      " × log₂($/hour). " : "") + "Ranked by score minus expected score, highest first."
    : "Value subtracts " + fmtScore(slope) + " points per cost doubling relative to $1. Vs. fit shows the margin over the line.";
  $("plotNote").classList.toggle("hidden", !window.Plotly || !rows.length);
  if (!rows.length) {
    currentRows = [];
    $("decisionNote").textContent = "";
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
  $("kpiTopModel").innerHTML = rows.filter(r => r.rank === 1).map(r => nameOf(r) + extraTag(r)).join(" / ");
  $("decisionNote").innerHTML = decisionNote(rows, slope, isSub, subs);
  if (rows[1]?.rank === 1) {
    $("decisionNote").textContent = "Joint leaders. See the ranking table for individual prices and sources.";
    $("kpiTopSub").textContent = showMetric(top) + (byHour ? " vs. fit" : " value");
  } else $("kpiTopSub").textContent = (arena ? sourceLabel(top) + " · " : "") + showMetric(top) + (byHour ? " vs. fit · " : " value · ") + priceLabel(top.eff_cost) + " per " + basis();
  $("kpiScore").textContent = fmtScore(best.score);
  $("kpiScoreSub").innerHTML = nameOf(best) + extraTag(best) + " · " + priceLabel(best.eff_cost) + (arena ? " · " + sourceLabel(best) : "");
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

function minimumBudget(price, digits) {
  const scale = 10 ** digits;
  const units = Math.floor(price * scale);
  return ((units / scale < price ? units + 1 : units) / scale).toFixed(digits);
}
const centBudget = price => minimumBudget(price, 2);

function priceLabel(price) {
  if (currentMode !== "api") return fmtCost(price);
  const rounded = centBudget(price);
  if (Number(rounded) === price) return "$" + rounded;
  return "min $" + minimumBudget(price, 6) + " · cents $" + rounded;
}

function fmtCost(c) {
  return "$" + c.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: c < 0.10 ? 4 : c < 1 ? 3 : 2 });
}
