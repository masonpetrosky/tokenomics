function effortRank(val) {
  const key = String(val || "").toLowerCase();
  return Object.prototype.hasOwnProperty.call(EFFORT_ORDER, key) ? EFFORT_ORDER[key] : 99;
}

function compareRows(a, b) {
  const dir = sortDir === "asc" ? 1 : -1;
  let cmp = 0;

  switch (sortKey) {
    case "rank":
      cmp = a.rank - b.rank;
      break;
    case "model":
      cmp = a.model.localeCompare(b.model, undefined, { numeric: true, sensitivity: "base" });
      if (cmp !== 0) return cmp * dir;
      cmp = effortRank(a.effort) - effortRank(b.effort);
      if (cmp !== 0) return cmp;
      return a.rank - b.rank;
    case "share":
      cmp = a.share - b.share;
      break;
    case "provider":
      cmp = a.provider.localeCompare(b.provider, undefined, { sensitivity: "base" });
      break;
    case "effort":
      cmp = effortRank(a.effort) - effortRank(b.effort);
      if (cmp === 0) cmp = a.effort.localeCompare(b.effort, undefined, { sensitivity: "base" });
      break;
    case "eff_cost":
      cmp = a.eff_cost - b.eff_cost;
      break;
    case "duration":
    case "hourly":
      if (sortKey === "hourly" && byHour && $("units").value === "usd") {
        cmp = a.taskCost/a.mult - b.taskCost/b.mult;
        break;
      }
      if (a[sortKey] == null || b[sortKey] == null)
        return Number(a[sortKey] == null) - Number(b[sortKey] == null) || a.rank - b.rank;
      cmp = a[sortKey] - b[sortKey];
      break;
    case "score":
      cmp = a.score - b.score;
      break;
    case "value":
      cmp = byHour ? a.expected - b.expected : a.value - b.value;
      break;
    case "sae":
      cmp = a.sae - b.sae;
      break;
    case "pareto":
      cmp = Number(a.pareto) - Number(b.pareto);
      break;
  }

  if (cmp !== 0) return cmp * dir;
  return a.rank - b.rank;
}

// Name the budget behind the hours, since its inputs may be out of sight.
function hoursLabel() {
  if ($("units").value === "tokens") return currentMode === "api" ? "Hours for token budget" : "Hours within both limits";
  return currentMode === "api" ? "Hours for " + fmtPrice($("dollars").valueAsNumber || 0).replace(".00", "") : "Hours on this plan";
}

function updateSortHeaders() {
  $("monthlyHead").textContent = useLabel();
  const labels = {
    eff_cost: "$/" + basis(),
    hourly: $("units").value === "tokens" ? "Tokens/h" : byHour ? "$/coding task" : "$/hour",
    value: byHour ? "Expected quality" : "Value",
    sae: "Vs. line",
    duration: hoursLabel(),
    score: "Quality"
  };
  for (const [key, label] of Object.entries(labels)) {
    document.querySelector(`th[data-sort="${key}"]`).firstChild.textContent = label;
    $("phoneSort").querySelector(`option[value="${key}"]`).textContent = label;
  }
  document.getElementById("phoneSort").value = sortKey;
  const reverse = document.getElementById("reverseSort");
  reverse.dataset.direction = sortDir;
  reverse.setAttribute("aria-label", sortDir === "asc" ? "Sort descending" : "Sort ascending");
  document.querySelectorAll("th.sortable").forEach(th => {
    const key = th.dataset.sort;
    const isActive = key === sortKey;
    th.classList.toggle("sort-active", isActive);
    th.classList.toggle("sort-asc", isActive && sortDir === "asc");
    th.classList.toggle("sort-desc", isActive && sortDir === "desc");
    th.setAttribute("aria-sort", isActive ? (sortDir === "asc" ? "ascending" : "descending") : "none");
  });
}

function toggleSort(key) {
  if (sortKey === key) {
    sortDir = sortDir === "asc" ? "desc" : "asc";
  } else {
    sortKey = key;
    sortDir = DEFAULT_SORT_DIR[key] || "asc";
  }
  renderTable();
}

function fmtSigned(v) {
  return (v < 0 ? "−" : "+") + Math.abs(v).toFixed(1);
}

function formatRate(rate) {
  if (rate == null) return "—";
  return $("units").value === "tokens"
    ? tokenCount(rate) + " tok" : fmtCost(rate);
}

// Round token counts up to three digits, so a limit copied from the page is enough.
function tokenCount(n) {
  const step = 10 ** Math.max(0, Math.floor(Math.log10(n)) - 2), up = Math.ceil(n / step) * step;
  return up >= 1e6 ? (up / 1e6).toLocaleString("en-US") + " million" : up.toLocaleString("en-US");
}

// One agent running nonstop can use this many hours in an average month.
const MONTH_HOURS = 730;
// Round hours for reading, without letting a near miss look like enough.
function hoursFor(r, lead = "") {
  const text = r.duration < .1 ? "&lt;0.1" : wholeNumber(r.duration);
  return r.fits === false && text === wholeNumber($("hours").valueAsNumber) ? "just under " + text : lead + text;
}
function budgetHours(r) {
  if (currentMode !== "api" && r.fees[currentMode] == null) return "API only";
  if (r.duration == null) return "—";
  const hours = hoursFor(r);
  if (r.fits === false) return `<span class="over-budget">${hours} h${hours.startsWith("just") ? "" : ", short of " + wholeNumber($("hours").valueAsNumber)}</span>`;
  const agents = Math.ceil(r.duration / MONTH_HOURS);
  return hours + " h" + (agents > 1 ? `, needs ${agents.toLocaleString("en-US")} agents` : "");
}

function budgetTasks(r) {
  if (r.duration == null) return "";
  const tasks = r.duration * 3600 / r.usage.seconds;
  return (tasks < 0.1 ? "fewer than 0.1" : "about " + tasks.toLocaleString("en-US", {maximumFractionDigits: tasks < 10 ? 1 : 0})) + " coding tasks";
}

function updateUsage(rows) {
  const tokens = $("units").value === "tokens";
  const plan = currentMode !== "api";
  $("usdField").classList.toggle("hidden", tokens || plan);
  $("tokenField").classList.toggle("hidden", !tokens);
  const amount = tokens ? $("tokens").valueAsNumber : $("dollars").valueAsNumber;
  const hours = $("hours").valueAsNumber;
  const valid = (plan && !tokens || amount > 0) && hours > 0;
  $("fitsOnly").disabled = !valid;
  const included = r => !plan || r.fees[currentMode] != null;
  for (const r of rows) {
    const u = r.usage;
    r.hourly = u ? (tokens ? u.output : u.taskUSD / r.mult) * 3600 / u.seconds : null;
    // A plan covers only what its allowance supplies. A token limit comes on top of that.
    const limits = !u || !included(r) ? [] : [plan ? planHours(r) : Infinity, plan && !tokens ? Infinity : amount / r.hourly];
    const duration = Math.min(...limits);
    r.duration = duration > 0 && Number.isFinite(duration) ? duration : null;
    r.fits = valid && r.duration != null ? r.duration >= hours : null;
  }
  const timed = rows.filter(r => r.usage && included(r)), covered = timed.length;
  const fits = timed.filter(r => r.fits);
  const average = averageQuality(($("scoreSource").value === "aa" ? market : market[$("scoreSource").value]).records);

  $("scopeCounts").textContent = (valid
    ? `${fits.length} of the ${covered} settings with timing data cover these hours.`
    : `${covered} settings have timing data.`) +
    (covered < rows.length ? ` ${rows.length - covered} ${plan ? "lack timing or plan access" : "have no timing data"}.` : "");
  const best = [...fits].sort((a,b) => b.score - a.score || a.hourly - b.hourly)[0];
  const need = r => tokens ? tokenCount(r.hourly * hours) + " output tokens" : "$" + Math.ceil(r.hourly * hours).toLocaleString("en-US");
  const below = r => r.score < average ? `, below the average of ${average.toFixed(0)}` : "";
  const who = r => (plan ? escapeHTML(planName(r)) + " with " : "") + nameOf(r);
  // Name the cheapest better option for API budgets, or the longest-lasting one for plans.
  const step = valid && timed.filter(r => !r.fits && (!best || r.score > best.score))
    .sort((a,b) => plan ? b.duration - a.duration : a.hourly - b.hourly)[0];
  $("paceResult").innerHTML = !valid ? "Enter a positive budget and active hours."
    : (best ? `<b>${who(best)}</b>${extraTag(best)} covers your ${wholeNumber(hours)} hours with the highest quality, ${qualityLabel(best)}${below(best)}.`
      : `Nothing with timing data covers ${wholeNumber(hours)} hours.`) +
      (step ? ` ${best ? "The next step up" : "The closest option"} is ${who(step)} (quality ${fmtScore(step.score)}), which ` +
        (plan ? `gives you ${hoursFor(step, "about ")} hours.` : `needs about ${need(step)} a month.`) : "");
  $("paceNote").textContent = [plan && "Estimates assume you use the whole allowance.",
    plan && tokens && "The allowance and your token limit must both cover the hours.",
    tokens && "Counts output tokens only.",
    hours > MONTH_HOURS && "One agent running nonstop works about 730 hours a month, so this needs several in parallel."].filter(Boolean).join(" ");
  return $("fitsOnly").checked ? fits : rows;
}

function billingFlag(r) {
  return currentMode !== "api" && r.fees[currentMode] == null ? " · Separate API" : "";
}

function phoneEntry(r) {
  const effort = effortLabel(r.effort);
  const star = r.pareto
    ? '<svg class="pareto-star" role="img" aria-label="Efficient"><use href="#paretoStar"/></svg>'
    : "";
  return `
    <details data-setting="${escapeHTML(r.id)}">
      <summary>
        <span class="entry-rank">${r.rank}</span>
        <span class="entry-model">${escapeHTML(r.model)}${extraTag(r)}${billingFlag(r)}${star}</span>
        <span class="entry-value"><small>${byHour ? "Vs. line" : "Value"}</small> ${showMetric(r)}</span>
        <span class="entry-meta">
          <span><b>${effort}</b><i>·</i>${priceHTML(r.eff_cost)}/${basis()}</span>
          <span class="entry-score">Quality <b>${fmtScore(r.score)}${r.source ? `<small class="origin">${sourceLabel(r)}</small>` : ""}</b></span>
        </span>
        <svg class="entry-arrow" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="m5 9 7 7 7-7"/>
        </svg>
      </summary>
      <dl>
        <dt>${currentMode === "api" ? "Exact" : "Effective"} price</dt><dd>${exactPrice(r.eff_cost)}</dd>
        ${r.usage ? `<dt>${byHour && $("units").value === "usd" ? "$/coding task" : $("units").value === "tokens" ? "Tokens/h" : "$/hour"}</dt><dd>${secondaryCost(r)}</dd><dt>${hoursLabel()}</dt><dd>${budgetHours(r)}${r.duration == null ? "" : ", " + budgetTasks(r)}</dd><dt>Agent</dt><dd>${escapeHTML(r.usage.variant)}</dd><dt>${useLabel()}</dt><dd>${monthlyUse(r)}</dd>` : ""}
        <dt>Coding task time</dt><dd>${timeLabel(r)}</dd>
        <dt>Vs. line</dt><dd>${fmtSigned(r.sae)}</dd>
        <dt>API budget share</dt><dd>${fmtShare(r)}</dd>
        <dt>Released</dt><dd>${escapeHTML(r.released)}</dd>
        <dt>Data</dt><dd><a href="${escapeHTML(r.profile)}" target="_blank" rel="noopener">AA profile</a></dd>
        ${currentMode !== "api" ? `<dt>API price</dt><dd>${fmtCost(r.api_cost)}</dd><dt>Multiplier</dt><dd>${r.mult.toFixed(1)}×</dd>` : ""}
        <dt>Expected quality</dt><dd>${fmtScore(r.expected)}</dd>
        <dt>Efficient</dt><dd>${r.pareto ? "Yes" : "No"}</dd>
        <dt>Provider</dt><dd>${escapeHTML(r.provider)}</dd>
      </dl>
    </details>`;
}

function secondaryCost(r) {
  return byHour && $("units").value === "usd"
    ? fmtCost(r.taskCost / r.mult) + "/coding task" : formatRate(r.hourly) + "/h";
}

// What the chosen hours use, and what they complete. A plan covers it with its fee.
const useLabel = () => {
  const hours = $("hours").valueAsNumber || 0, tokens = $("units").value === "tokens";
  return `${tokens ? "Tokens in" : currentMode === "api" ? "Cost of" : "API value of"} ${wholeNumber(hours)} hours`;
};
function monthlyUse(r) {
  const hours = $("hours").valueAsNumber;
  if (!r.usage || !(hours > 0)) return "";
  const use = r.hourly * hours;
  const amount = $("units").value === "tokens" ? tokenCount(use)
    : use < 10 ? fmtPrice(use) : "$" + Math.round(use).toLocaleString("en-US");
  return `${amount}<small class="origin">about ${wholeNumber(hours*3600/r.usage.seconds)} coding tasks${billingFlag(r)}</small>`;
}

function timeLabel(r) {
  if (!r.usage) return "—";
  return (r.usage.seconds / 60).toFixed(1) + " min";
}

function renderTable() {
  updateSortHeaders();
  const q = document.getElementById("searchBox").value.trim().toLowerCase();
  const onlyPareto = document.getElementById("paretoOnly").checked;
  const words = q.split(/\s+/);
  const filtered = updateUsage(currentRows).filter(r => {
    const text = [r.model, r.provider, r.effort].join(" ").toLowerCase();
    return (!onlyPareto || r.pareto) && words.every(w => text.includes(w));
  });

  const sorted = [...filtered].sort(compareRows);

  const emptyMessage = $("fitsOnly").checked && $("fitsOnly").disabled
    ? "Budget filter paused. Enter positive hours and a positive budget to see results."
    : "No matching settings";
  const expanded = new Set([...$("phoneList").querySelectorAll("details[open]")].map(el => el.dataset.setting));
  document.getElementById("phoneList").innerHTML = sorted.length
    ? sorted.map(phoneEntry).join("")
    : `<p>${emptyMessage}</p>`;

  for (const el of $("phoneList").querySelectorAll("details")) {
    if (expanded.has(el.dataset.setting)) el.open = true;
  }
  if (!sorted.length) {
    applyLimit(0);
    document.getElementById("tableBody").innerHTML =
      `<tr><td colspan="14" class="empty">${emptyMessage}</td></tr>`;
    return;
  }

  const top = Math.max(...currentRows.map(metric));
  const gap = r => `<small class="gap">${metric(r) === top ? "" : "−" + (top - metric(r)).toFixed(1)}</small>`;
  document.getElementById("tableBody").innerHTML = sorted.map(r => {
    const star = r.pareto
      ? ' <svg class="pareto-star" role="img" aria-label="Efficient"><use href="#paretoStar"/></svg>' : "";
    return `
      <tr>
        <td class="num">${r.rank}</td>
        <td><a href="${escapeHTML(r.profile)}" target="_blank" rel="noopener">${escapeHTML(r.model)}</a>${r.effort === "unspecified" ? "" : ` <span class="effort">${effortLabel(r.effort)}</span>`}${extraTag(r)}${star}</td>
        <td data-col="provider">${swatch(r.pgrp)}${escapeHTML(r.provider)}</td>
        <td class="num" data-col="value">${byHour ? "" : gap(r)}<b>${fmtScore(byHour ? r.expected : r.value)}</b></td>
        <td class="num" data-col="sae" title="Expected quality ${fmtScore(r.expected)}">${byHour ? gap(r) : ""}<span class="${r.sae >= 0 ? "pos" : "neg"}">${fmtSigned(r.sae)}</span></td>
        <td class="num">${fmtScore(r.score)}${r.source ? `<small class="origin">${sourceLabel(r)}</small>` : ""}</td>
        <td class="num">${priceHTML(r.eff_cost)}${billingFlag(r)}</td>
        <td class="num">${byHour && $("units").value === "usd" ? fmtPrice(r.taskCost/r.mult) : $("units").value === "tokens" || r.hourly == null ? formatRate(r.hourly) : fmtPrice(r.hourly)}</td>
        <td data-col="effort">${effortLabel(r.effort)}</td>
        <td class="num" data-col="duration" title="${budgetTasks(r)}">${budgetHours(r)}</td>
        <td class="num" data-col="monthly">${monthlyUse(r) || "—"}</td>
        <td data-col="agent">${r.usage ? `<span title="${escapeHTML(r.usage.variant)} · ${escapeHTML(r.usage.agentId)}">${escapeHTML(r.usage.agent)}</span> · ${timeLabel(r)}` : "—"}</td>
        <td data-col="pareto">${r.pareto ? "Yes" : '<span class="muted">No</span>'}</td>
        <td class="num" data-col="share">${fmtShare(r)}</td>
      </tr>
    `;
  }).join("");
  applyLimit(sorted.length);
  fitTable();
}

// Show the top of the list first. Phones add 20 rows at a time.
const narrow = window.matchMedia("(max-width: 720px)");
let rowLimit = 0;
function applyLimit(count) {
  const limit = Math.max(rowLimit, narrow.matches ? 10 : 20);
  // Count only the rows on screen, so nobody takes a setting further down for a missing one.
  $("tableMeta").innerHTML = `<span>Showing </span>${Math.min(count, limit)} of ${currentRows.length}<span> settings</span>`;
  for (const list of [$("phoneList"), $("tableBody")]) {
    [...list.children].forEach((el, i) => el.classList.toggle("hidden", i >= limit));
  }
  const more = $("showMore");
  more.classList.toggle("hidden", count <= limit && !rowLimit || count <= (narrow.matches ? 10 : 20));
  more.textContent = count <= limit ? "Show fewer" : narrow.matches ? `Show ${Math.min(20, count - limit)} more` : "Show all " + count;
}

function showMore() {
  const total = $("tableBody").children.length;
  const limit = Math.max(rowLimit, narrow.matches ? 10 : 20);
  rowLimit = total <= limit ? 0 : narrow.matches ? limit + 20 : total;
  applyLimit(total);
  if (!rowLimit) $("ranking").scrollIntoView();
}

const OPTIONAL_COLUMNS = ["sae", "effort", "duration", "monthly", "agent", "pareto", "share"];
// Rank by margin over the fit in the hourly view, so show that margin in place of value.
function fitTable() {
  const table = $("rankTable"), wrap = table.parentElement;
  for (const key of OPTIONAL_COLUMNS)
    table.classList.toggle("hide-" + key, !$("col_" + key).checked && !(key === "sae" && byHour));
  table.classList.toggle("hide-value", byHour && !$("col_sae").checked);
  // The header can only stick to the page while the table needs no sideways scrolling.
  wrap.classList.remove("wide");
  const wide = table.scrollWidth > wrap.clientWidth + 1;
  wrap.classList.toggle("wide", wide);
  $("wideHint").classList.toggle("hidden", !wide);
  // Let keyboard users scroll the table when it overflows.
  if (wide) wrap.tabIndex = 0; else wrap.removeAttribute("tabindex");
}
