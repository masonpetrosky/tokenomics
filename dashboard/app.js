const market = JSON.parse(document.getElementById("market-data").textContent);
const {colors: COLORS, darkColors: DARK_COLORS, tiers: TIER_PRESETS, efforts: EFFORT_ORDER,

  defaultTier, planNotes, planNames} = market;
// Publish provider colors once so the chart, legend and tables always agree.
document.head.append(Object.assign(document.createElement("style"), {textContent:
  [[COLORS, ":root{", "}"], [DARK_COLORS, "@media (prefers-color-scheme: dark){:root{", "}}"]].map(([set, open, close]) =>
    open + Object.entries(set).map(([name, color]) => `--p-${name}:${color}`).join(";") + close).join("")}));
const SHAPES = {
  Anthropic: ["circle", '<circle cx="6" cy="6" r="5"/>'],
  Google: ["square", '<rect x="1.5" y="1.5" width="9" height="9"/>'],
  OpenAI: ["diamond", '<path d="M6 0l6 6-6 6-6-6z"/>'],
  Muse: ["triangle-up", '<path d="M6 .5l6 10.5H0z"/>'],
  Other: ["circle-open", '<circle cx="6" cy="6" r="4" fill="none" stroke-width="2"/>'],
};
const swatch = p => `<svg class="dot" aria-hidden="true" viewBox="0 0 12 12" style="color:var(--p-${p})">${SHAPES[p][1]}</svg>`;
let byHour = false;
let budgetTouched = false;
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
const fmtScore = x => x.toFixed(1);
const fmtShare = r => (100*r.share).toFixed(2) + "%";
// Compare raw labels. Encode only when interpolating them into HTML.
const entities = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
const escapeHTML = value => value.replace(/[&<>"']/g, ch => entities[ch]);
const nameOf = r => escapeHTML(r.model) + (r.effort === "unspecified" ? "" : " " + effortLabel(r.effort));
const effortLabel = e => e === "xhigh" ? "xHigh" : escapeHTML(e.charAt(0).toUpperCase() + e.slice(1));
const prettyEffort = s => s.replace(/ (non-reasoning|minimal|low|medium|high|xhigh|max)\b/g, (_, e) => " " + effortLabel(e));
const extraTag = r => r.extra && currentMode !== "api" ? ' <span class="star-note">*</span>' : "";


// Slider positions are evenly spaced in log cost, like the chart.
const SLIDER_LOW = 0.01;
const sliderHigh = () => Math.max(Number($("budgetCap").dataset.limit) / 100, $("budgetDollars").valueAsNumber || 0);
const sliderToDollars = t => Number((SLIDER_LOW * (sliderHigh() / SLIDER_LOW) ** (t / 1000)).toFixed(2));
const dollarsToSlider = cap => cap <= SLIDER_LOW ? 0 :
  Math.round(1000 * Math.log(cap / SLIDER_LOW) / Math.log(sliderHigh() / SLIDER_LOW));
let redraw = null;

// Accept the rounded price shown on the page, so a listed price always buys that setting.
const shownPrice = c => Number(fmtPrice(c).replace(/[$,]/g, ""));
const affordable = (rows, cap) => rows.filter(r => Math.min(r.api_cost, shownPrice(r.api_cost)) <= cap)
  .sort((a,b) => b.score-a.score || a.api_cost-b.api_cost)[0];

function updateBudget(fromSlider = false) {
  const cap = $("budgetDollars").valueAsNumber;
  if (!Number.isFinite(cap) || cap < 0) {
    $("budgetResult").textContent = "Enter a nonnegative dollar amount.";
    return;
  }
  if (!fromSlider) $("budgetCap").value = dollarsToSlider(cap);
  $("budgetCap").setAttribute("aria-valuetext", fmtPrice(cap) + " per " + basis());
  const best = affordable(currentRows, cap), top = currentRows[0];
  const cheapest = [...currentRows].sort((a,b) => a.api_cost - b.api_cost || b.score - a.score)[0];
  $("budgetResult").innerHTML = (best
    ? `The highest quality you can get for ${fmtCost(cap)} per ${basis()} is <b>${nameOf(best)}</b>, with quality ${qualityLabel(best)}` +
      (shownPrice(best.api_cost) === cap ? "." : ` at ${priceHTML(best.api_cost)}.`) + (best === top ? " It is also the best value." : "")
    : !cheapest ? "No settings match your filters."
    : `Nothing fits ${fmtCost(cap)} per ${basis()}. The cheapest is <b>${nameOf(cheapest)}</b> at ${priceHTML(cheapest.api_cost)}, with quality ${qualityLabel(cheapest)}.` +
      (cheapest === top ? " It is also the best value." : "")) +
    (top && top !== cheapest && Math.min(top.api_cost, shownPrice(top.api_cost)) > cap ? ` The best value, ${nameOf(top)}, costs ${priceHTML(top.api_cost)}.` : "");
}

// Plans only need the monthly question. Pay per use can switch between the two.
function showBudgetMode() {
  const isSub = currentMode !== "api", month = isSub || $("budget_month").checked;
  $("budgetSwitch").classList.toggle("hidden", isSub);
  $("budgetPanel").classList.toggle("hidden", month);
  $("monthPanel").classList.toggle("hidden", !month);
  $("usageTitle").textContent = isSub ? "How many hours of work do you need?" : "What fits your budget?";
  $("units").options[0].textContent = isSub ? "Plan allowance" : "US dollars";
  $("units").options[1].textContent = isSub ? "Plan and tokens" : "Output tokens";
  if (!month) $("fitsOnly").checked = false;
}

// Compare a pick with the best value in plain terms.
function comparePick(r, top) {
  if (r.id === top.id) return "Also the best value.";
  const gap = r.score - top.score, ratio = r.eff_cost / top.eff_cost;
  const points = pointsBelow(Math.abs(gap)) + (gap >= 0 ? " above" : " below") + " the best value";
  return points + (ratio > 1 ? `, at ${ratio.toFixed(ratio < 10 ? 1 : 0)}× the price.` : `, for ${Math.round(100 * (1 - ratio))}% less.`);
}

function renderPicks(rows, paretoRows, tied) {
  const top = rows[0], best = paretoRows.at(-1), cheap = byHour ? 1 : 0.10;
  const describe = r => `Quality ${fmtScore(r.score)} at ${priceHTML(r.eff_cost)} per ${basis()}` + (byHour ? `<br>${fmtPrice(r.taskCost)} per coding task` : "") + (r.source ? "<br>" + cardSource(r) : "");
  for (const id of ["kpiPlan", "kpiScorePlan", "kpiCheapPlan"]) $(id).textContent = "";
  $("kpiTopSub").innerHTML = tied ? "Quality and price differ between them." : describe(top);
  $("kpiCompare").innerHTML = tied ? "" : best.id === top.id ? "It also has the highest quality in this view."
    : best.eff_cost > top.eff_cost ? pointsBelow(best.score - top.score) + " below " + nameOf(best) +
      " for " + (top.eff_cost < .01 * best.eff_cost ? "over 99" : Math.round(100 * (1 - top.eff_cost / best.eff_cost))) + "% less" : "";
  $("scoreTitle").textContent = "Highest quality";
  $("kpiScore").innerHTML = nameOf(best);
  $("kpiScoreSub").innerHTML = describe(best);
  $("kpiScoreGap").textContent = tied ? "" : comparePick(best, top);
  const pick = paretoRows.filter(r => r.eff_cost < cheap).at(-1);
  $("cheapTitle").textContent = "Highest quality under $" + cheap.toFixed(2) + " per " + basis();
  $("kpiCheap").innerHTML = pick ? nameOf(pick) : "—";
  $("kpiCheapSub").innerHTML = pick ? describe(pick) : "No setting costs this little";
  $("kpiCheapGap").textContent = pick && !tied ? comparePick(pick, top) : "";
}

const planName = r => r.fees[currentMode] == null ? "Pay per use" : planNames[currentMode][r.provider] || r.provider;
const wholeNumber = n => n.toLocaleString("en-US", {maximumFractionDigits: n < 10 ? 1 : 0});
// Work covered by one month's fee when the whole allowance is used.
const planHours = r => r.usage ? r.fees[currentMode] * r.mult * r.usage.seconds / (3600 * r.usage.taskUSD) : null;
const planTasks = r => r.fees[currentMode] * r.mult / (byHour ? r.taskCost : r.api_cost);
// Hours from parallel agents add up, so say how many agents a large figure takes.
const hoursText = r => {
  const hours = planHours(r), agents = Math.round(hours / MONTH_HOURS);
  return `About ${wholeNumber(hours)} hours of agent work a month` + (agents > 1 ? `, or ${agents} agents running nonstop` : "");
};
// Say why this plan beats the next provider's best option.
function planReason(top, onPlan) {
  const rival = onPlan.find(r => r.provider !== top.provider);
  if (!rival || top.fees[currentMode] == null) return "";
  const ratio = rival.eff_cost / top.eff_cost, gap = top.score - rival.score;
  const unit = (byHour ? "hours" : "tasks") + (top.fees[currentMode] === rival.fees[currentMode] ? "" : " per dollar");
  const amount = ratio >= 2 ? `${ratio.toFixed(1)}× the ${unit} of ` : Math.abs(ratio - 1) < .005 ? `The same ${unit} as `
    : `${Math.round(100 * Math.abs(ratio - 1))}% ${ratio > 1 ? "more" : "fewer"} ${unit} than `;
  const quality = Math.abs(gap) < 1 ? "about the same quality" : `${pointsBelow(Math.abs(gap))} ${gap > 0 ? "higher" : "lower"} quality`;
  return `<b>${amount}${escapeHTML(planName(rival))}</b> using ${nameOf(rival)}, ${ratio > 1 === gap >= 0 || Math.abs(gap) < 1 ? "with" : "but"} ${quality}.`;
}
const taskKind = () => byHour ? "coding tasks" : "benchmark tasks";

// Compare a plan pick with the best value by the work each month covers.
function comparePlan(r, top) {
  if (r.id === top.id) return "Also the best value.";
  if (top.fees[currentMode] == null) return "";
  const gap = r.score - top.score;
  const quality = Math.abs(gap) < 1 ? "About the same quality as" : `${pointsBelow(Math.abs(gap))} ${gap > 0 ? "above" : "below"}`;
  const change = (amount, unit) => {
    const ratio = amount(r) / amount(top);
    return ratio >= 2 ? `${ratio.toFixed(1)}× the ${unit}` : Math.abs(ratio - 1) < .005 ? `the same ${unit}`
      : `${Math.round(100 * Math.abs(ratio - 1))}% ${ratio > 1 ? "more" : "fewer"} ${unit}`;
  };
  // Lead with hours when they set the ranking.
  const agree = planHours(r) > planHours(top) === planTasks(r) > planTasks(top);
  return `${quality} the best value, with ${byHour ? `${change(planHours, "hours")} ${agree ? "and" : "but"} ` : ""}${change(planTasks, "tasks")}.`;
}

// Average the whole score source, including settings without agent timing.
const averageQuality = records => records.reduce((sum,r) => sum + r.score, 0) / records.length;

function renderPlans(rows, market, tied) {
  const top = rows[0], onPlan = rows.filter(r => r.fees[currentMode] != null);
  const tasks = r => `About ${wholeNumber(planTasks(r))} ${taskKind()} a month`;
  // Lead with whichever measure ranks this view, tasks or hours.
  const work = r => r.fees[currentMode] == null ? priceHTML(r.eff_cost) + " per " + basis() : byHour ? hoursText(r) : tasks(r);
  const describe = r => "Quality " + fmtScore(r.score) + (r.source ? "<br>" + cardSource(r) : "");
  $("kpiPlan").textContent = tied ? "" : planName(top);
  $("kpiCompare").innerHTML = tied ? "" : work(top);
  const other = top.fees[currentMode] == null ? "" : byHour ? tasks(top) : top.usage ? hoursText(top) : "";
  $("kpiTopSub").innerHTML = [describe(top), other, tied ? "" : planReason(top, onPlan)].filter(Boolean).join("<br>");
  const best = [...onPlan].sort((a,b) => b.score-a.score || a.eff_cost-b.eff_cost)[0];
  // The cheapest models stretch furthest, so ask for at least average quality.
  const average = averageQuality(market);
  const most = onPlan.filter(r => r.score >= average).sort((a,b) => planTasks(b) - planTasks(a))[0];
  $("scoreTitle").textContent = "Highest quality on a plan";
  $("cheapTitle").textContent = "Most tasks with above-average quality";
  for (const [id, r] of [["kpiScore", best], ["kpiCheap", most]]) {
    $(id + "Plan").textContent = r ? planName(r) : "";
    $(id).innerHTML = r ? nameOf(r) + extraTag(r) : "—";
    $(id + "Sub").innerHTML = r ? describe(r) : "";
    $(id + "Gap").innerHTML = !r ? "" : [id === "kpiCheap" ? tasks(r) : work(r), tied ? "" : comparePlan(r, top)].filter(Boolean).join("<br>");
  }
  const plans = new Map();
  for (const r of onPlan) if (!plans.has(r.provider)) plans.set(r.provider, r);
  $("planTitle").textContent = `Compare the $${currentMode.slice(3)} plans`;
  $("planIntro").textContent = "Each row shows the plan’s best-value model, with the strongest value first.";
  $("planValue").textContent = byHour ? "Vs. line" : "Value";
  $("agentNote").classList.toggle("hidden", ![...plans.values()].some(r => planHours(r) > MONTH_HOURS));
  $("planTasks").textContent = (byHour ? "Coding" : "Benchmark") + " tasks a month";
  $("planRows").innerHTML = [...plans.values()].map(r => `<tr>
    <th scope="row">${swatch(r.pgrp)}${escapeHTML(planName(r))} <span class="fee">$${r.fees[currentMode]}/mo</span></th>
    <td data-label="Best-value model">${nameOf(r)}${extraTag(r)}</td>
    <td class="num" data-label="Quality">${fmtScore(r.score)}</td>
    <td class="num" data-label="${byHour ? "Vs. line" : "Value"}">${showMetric(r)}</td>
    <td class="num" data-label="Agent hours a month">${r.usage ? wholeNumber(planHours(r)) : "—"}</td>
    <td class="num" data-label="${byHour ? "Coding" : "Benchmark"} tasks a month">${wholeNumber(planTasks(r))}</td></tr>`).join("");
}

const pointsBelow = gap => gap < 1 ? "Less than 1 point"
  : Math.round(gap) + (Math.round(gap) === 1 ? " point" : " points");
// List every departure from the default view while the panel is closed.
function customSummary(selection, active, isSub, subs) {
  const notes = [];
  if (selection !== "aa") notes.push(selection === "arena" ? "Arena scores" : "Measured Arena scores");
  const hidden = [...document.querySelectorAll(".prov-chk")].filter(el =>
    !active.has(el.value) && !el.parentElement.classList.contains("hidden")).length;
  if (hidden) notes.push(hidden + (hidden === 1 ? " provider hidden" : " providers hidden"));
  if (isSub && $("extraPlans").checked) notes.push("unverified settings included");
  if (isSub && SLIDER_KEYS.some(k => !$("sl_" + k).disabled && subs[k] !== TIER_PRESETS[currentMode][k]))
    notes.push("custom multipliers");
  $("customSummary").textContent = notes.length ? notes.join(" · ") : "";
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
      return '<tr><th scope="row"><span>' + escapeHTML(model) + '</span></th>' + cols.map(c => {
        const r = efforts.get(c);
        if (!r) return '<td class="num muted none">—</td>';
        const label = showMetric(r) + extraTag(r);
        return '<td class="num" data-label="' + effortLabel(c) + '">' + (metric(r) === max ? '<b class="badge b-par">' +
          label + '</b>' : label) + '</td>';
      }).join("") + '</tr>';
    }).join("") + '</tbody>';
}

const sourceLabel = r => [r.source, r.preliminary && "preliminary", r.interval].filter(Boolean).join(" · ");
// Say it in plain words on the cards. The table keeps the exact terms.
const cardSource = r => (r.source === "Measured" ? "Measured by Arena" : "Estimated from its other efforts") + (r.preliminary ? " (preliminary)" : "") +
  (r.source === "Measured" && r.interval ? ", range " + r.interval.replace("Reported CI ", "") : "");
const qualityLabel = r => fmtScore(r.score) + (r.source ? r.source === "Measured" ? " (measured)" : " (estimated)" : "");

function renderHorizons(source) {
  const settings = new Map(source.records.map(r => [r.id, r]));
  const items = source.horizons.map(h => {
    const winners = h.winners.map(id => nameOf(settings.get(id))).join(" / ");
    return `<li><b>$${h.low}–$${h.high}/h</b> · ${winners} · ${h.slope.toFixed(2)} points per doubling · ${(100*h.plateau).toFixed(1)}% at maximum quality</li>`;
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
      changes.push(`<tr><td>${escapeHTML(prettyEffort(trial.label))}</td><td>${winners.map(nameOf).join(" / ")}</td><td>${(best-next).toFixed(2)}</td></tr>`);
    }
  }
  $("stressSummary").textContent = "The winner changes in " + changes.length + " of " + trials.length + " tests that change one input";
  $("stressResults").innerHTML = changes.length ? "<table><thead><tr><th>Changed input</th><th>New leader</th><th>Lead</th></tr></thead><tbody>" + changes.join("") + "</tbody></table>" : "The same leader held in every trial.";
}

function decisionNote(rows, slope, isSub, subs) {
  const top = rows[0];
  const notes = [];
  if (byHour) notes.push((3600/top.usage.seconds).toFixed(2) + " coding tasks an hour, at " + fmtPrice(top.taskCost/top.mult) + " each.");
  if (isSub) {
    if (top.fees[currentMode] == null) notes.push("Separate API billing.");
    else {
      const changed = subs[top.family] !== TIER_PRESETS[currentMode][top.family];
      notes.push("The monthly fee buys " + top.mult.toFixed(1) + "× its price in API usage.",
        (changed ? "Custom allowance" : escapeHTML(top.allowanceSource[currentMode])) + ".");
    }
  }
  if (top.source && top.source !== "Measured") {
    const observed = rows.find(r => r.source === "Measured");
    if (top.anchorGap) notes.push(top.anchorGap.toFixed(1) + " AA points from the nearest measurement.");
    if (observed) notes.push("Best measured here: " + nameOf(observed) + (observed.preliminary ? " (preliminary)." : "."));
  }
  return notes.join("<br>");
}

// State how firm the result is, in the winner card and again in the reliability section.
function renderCaution(rows, records, source, slope, isSub, active, subs) {
  const top = rows[0], next = rows[1], tied = next?.rank === 1, card = [], section = [];
  const filtered = records.some(r => !active.has(r.pgrp) && (!isSub || r.plan));
  const stable = $("stabilityNote");
  if (stable) {
    stable.dataset.text ??= stable.textContent;
    stable.textContent = (filtered ? "Across all providers, " : "") + stable.dataset.text;
  }
  const showStable = stable && !isSub && !byHour && source === market;
  if (byHour) card.push(isSub ? "Ranking by hours favors slower models, so check the tasks a month too."
    : "Hourly cost favors slower models, so check the cost per coding task too.");
  if (isSub && !tied) {
    const cross = planCrossover(rows, slope, currentMode);
    if (cross) {
      const custom = subs[top.family] !== TIER_PRESETS[currentMode][top.family], {rival} = cross;
      const who = rival.fees[currentMode] == null ? nameOf(rival) + " at API prices" : escapeHTML(planName(rival)) + " using " + nameOf(rival);
      section.push(`This depends on ${custom ? "your custom allowance" : "an estimated allowance"}: the fee buys about ${top.mult.toFixed(0)}× its price in API usage. ` +
        `Below about ${cross.threshold.toFixed(0)}×, ${rival.fees[currentMode] != null && planName(rival) === planName(top)
          ? nameOf(rival) + " would be the better model to use" : who + " would win"}.`);
    }
  }
  if (!isSub && byHour && source.horizons.length) {
    const names = new Map(source.records.map(r => [r.id, r]));
    const main = source.horizons[0].winners, others = source.horizons.slice(1);
    const changes = new Map();
    for (const h of others) {
      if (h.winners.some(id => main.includes(id))) continue;
      const winner = h.winners.map(id => nameOf(names.get(id))).join(" / ");
      changes.set(winner, [...(changes.get(winner) || []), `$${h.low}–$${h.high}`]);
    }
    const text = changes.size ? [...changes].map(([winner, ranges]) =>
      `${winner} wins instead if we fit the value line over ${ranges.join(" or ")} an hour.`).join(" ")
      : "The winner stays the same in the other budget ranges we tested.";
    section.push((filtered ? "Across all providers: " : "") + text);
    if (!filtered) card.push(text);
  }
  if (isSub) card.push(...section);
  if (top.source && top.source !== "Measured") {
    const text = `Arena hasn’t measured ${nameOf(top)}, so its quality is an estimate.`;
    card.push(text);
    section.push(text);
  }
  if (!isSub && !byHour && next && !tied) {
    const gap = metric(top) - metric(next);
    const text = `${gap < slope / 4 ? "Close result: " : "Second place: "}${nameOf(next)} is ${gap.toFixed(1)} value points behind.`;
    card.unshift(text + (showStable && !filtered ? ` ${nameOf(top)} stays first in ${stable.dataset.wins} of ${stable.dataset.tests} tests of our method.` : ""));
    if (!showStable) section.unshift(text);
  }
  $("caution").innerHTML = card.join(" ");
  $("confidence").innerHTML = section.join(" ");
  $("confidence").classList.toggle("hidden", !section.length);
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
  if (changed) budgetTouched = false;
  cap.setAttribute("aria-label", "API budget per " + basis());
  document.querySelectorAll(".basis").forEach(el => el.textContent = basis());
  document.querySelectorAll(".fit-range").forEach(el =>
    el.textContent = "$" + low.toFixed(2) + "–$" + high + " per " + basis());
  $("topTitle").textContent = currentMode === "api" ? "Best value per " + basis() : "Best value at $" + currentMode.slice(3) + " a month";
  $("rankTitle").textContent = byHour ? "Hourly value ranking" : "Value ranking";
  $("effortMetric").textContent = byHour ? "result vs. line" : "value";
  $("aaIntro").hidden = arena;
  $("arenaIntro").hidden = !arena;
  if (arena) $("arenaIntro").innerHTML = 'Quality uses <a href="https://arena.ai/leaderboard/agent" target="_blank" rel="noopener">Agent Arena</a> scores from ' + new Date(source.date + "T12:00").toLocaleDateString("en-US", {month: "long", day: "numeric", year: "numeric"}) +
    ", based on real user sessions. The average model scored about 1000 in July 2026, and the settings here average " + averageQuality(source.records).toFixed(0) + ".";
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
  document.querySelectorAll(".rate").forEach(el => el.textContent = slope.toFixed(1));
  const extras = records.filter(r => r.extra).length;
  $("extraCount").textContent = extras;
  const active = new Set(Array.from(document.querySelectorAll(".prov-chk:checked")).map(c => c.value));
  const isSub = currentMode.startsWith("sub");
  const extra = $("extraPlans").checked;
  $("otherProvWrap").classList.toggle("hidden", !records.some(r => (!isSub || r.plan) && r.pgrp === "Other"));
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
  if ($("stability")) for (const id of ["stability", "stabilityNote"]) $(id).classList.toggle("hidden", isSub || arena || byHour);
  $("planPanel").classList.toggle("hidden", !isSub);
  $("kpis").classList.toggle("plans", isSub);
  showBudgetMode();
  $("plotNote").textContent = isSub
    ? "The farther a setting sits above the value line, the better its value. Costs assume you use the whole allowance."
    : "The farther a setting sits above the value line, the better its value. The line is fitted to the shaded $" + low.toFixed(2) + "–$" + high + " range.";
  const subs = getSliderSubs();
  const {rows, efficient, paretoRows, intercept} =
    rankMarket(records, active, isSub, extra, subs, slope, apiIntercept, currentMode);
  renderStress(rows, source.stress[basis()]);
  $("extraNote").classList.toggle("hidden", !rows.some(r => r.extra));
  $("reliability").classList.toggle("hidden", !rows.length);
  customSummary(selection, active, isSub, subs);
  const modelCount = new Set(rows.map(r => r.model)).size;
  $("coverage").textContent = rows.length
    ? `${rows.length} settings across ${modelCount} ${modelCount === 1 ? "model" : "models"}` : "AI models";
  $("fitExplanation").textContent = byHour
    ? "Vs. line is how far each setting’s quality sits above or below what the value line predicts for its price, in points."
    : "Value starts from quality. It loses " + slope.toFixed(1) + " points for each doubling of cost above $1 and gains " + slope.toFixed(1) + " for each halving below $1.";
  const filtered = records.some(r => !active.has(r.pgrp) && (!isSub || r.plan));
  const untimed = byHour ? source.records.filter(r => r.hourCost == null && inView(r, active, isSub, extra)).length : 0;
  $("keyText").textContent = (byHour ? "Vs. line is quality above what the price predicts." : "Value weighs quality against price.") +
    (untimed ? ` ${untimed} more ${untimed === 1 ? "setting has" : "settings have"} no timing data, so you’ll only see ${untimed === 1 ? "it" : "them"} when you rank by cost per task.` : "") +
    (filtered ? " Ranks cover only the providers you selected." : "");
  $("plotNote").classList.toggle("hidden", !window.Plotly || !rows.length);
  if (!rows.length) {
    currentRows = [];
    redraw = null;
    $("legend").innerHTML = "";
    $("chart").removeAttribute("role");
    $("chart").removeAttribute("aria-label");
    $("chartTitle").textContent = "Quality and cost";
    $("decisionNote").textContent = "";
    $("kpiCompare").textContent = "";
    $("why").classList.add("hidden");
    ["kpiTopModel","kpiScore","kpiScoreSub","kpiCheap","kpiCheapSub"]
      .forEach(id => $(id).textContent = "—");
    ["kpiPlan","kpiScorePlan","kpiCheapPlan","kpiScoreGap","kpiCheapGap","planRows"].forEach(id => $(id).textContent = "");
    $("kpiTopSub").textContent = "No matching settings";
    if (window.Plotly) Plotly.purge("chart");
    $("chart").style.height = "auto";
    $("caution").textContent = "";
    $("chart").innerHTML = `<p>${document.querySelector(".prov-chk:checked:not(.hidden *)")
      ? "No matching settings" : "No providers selected"}</p><button type="button" class="reset-btn">Reset this view</button>`;
    $("chart").querySelector("button").addEventListener("click", () => $("resetBtn").click());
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

  const top = rows[0], tied = rows[1]?.rank === 1;
  $("kpiTopModel").innerHTML = rows.filter(r => r.rank === 1).map(r => nameOf(r) + extraTag(r)).join(" / ");
  $("decisionNote").innerHTML = decisionNote(rows, slope, isSub, subs);
  renderCaution(rows, records, source, slope, isSub, active, subs);
  $("whyTitle").textContent = isSub ? "Plan assumptions" : "About this result";
  if (isSub) renderPlans(rows, source.records, tied);
  else renderPicks(rows, paretoRows, tied);
  if (tied) $("decisionNote").textContent = "Joint leaders. See the ranking table for individual prices and sources.";
  $("chartTitle").innerHTML = tied ? "Several settings tie for best value"
    : nameOf(top) + " leads on value at " + priceHTML(top.eff_cost) + " per " + basis();
  // Start at the winner's price, where the best value is also the best quality the budget can buy.
  if (!isSub && !budgetTouched) $("budgetDollars").value = fmtPrice(top.api_cost).replace(/[$,]/g, "");
  $("why").classList.toggle("hidden", !$("decisionNote").textContent);
  updateBudget();
  renderEfforts(rows);
  renderTable();
  redraw = () => renderPlot(rows,paretoRows,gridX,gridY,isSub,yMin,yMax,low,high);
  redraw();
}

// Round for reading. Keep the exact price in a tooltip.
const fmtPrice = c => "$" + (c >= 0.1 || c === 0
  ? c.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  : c.toPrecision(2));
// Plan prices rest on an estimated allowance, so show three digits at most.
const exactPrice = c => "$" + Number(c.toPrecision(currentMode === "api" ? 6 : 3));
const priceHTML = c => `<span class="price" title="${currentMode === "api" ? "exactly" : "about"} ${exactPrice(c)}">${fmtPrice(c)}</span>`;

function fmtCost(c) {
  return "$" + c.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: c < 0.10 ? 4 : c < 1 ? 3 : 2 });
}
