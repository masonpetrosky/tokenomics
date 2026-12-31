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

function updateSortHeaders() {
  const labels = {
    eff_cost: "$/" + basis(),
    hourly: $("units").value === "tokens" ? "Tokens/h" : byHour ? "$/coding task" : "$/hour",
    value: byHour ? "Expected" : "Value",
    sae: byHour ? "Above expected" : "Vs. fit",
    score: $("scoreSource").value !== "aa" ? "Arena score" : "Quality"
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
  return (v >= 0 ? "+" : "") + v.toFixed(2);
}

function formatRate(rate) {
  if (rate == null) return "—";
  return $("units").value === "tokens"
    ? Math.round(rate).toLocaleString("en-US") + " tok" : fmtCost(rate);
}

function budgetHours(r) {
  if (currentMode !== "api" && r.fees[currentMode] == null && $("units").value === "usd") return "API only";
  if (r.duration == null) return "—";
  const tasks = r.duration * 3600 / r.usage.seconds;
  const hours = r.duration < .1 ? "&lt;0.1" : r.duration.toFixed(1);
  const label = r.fits === false ? `<span class="over-budget">${hours} h · over</span>` : hours + " h";
  return label + " · " + (tasks < 0.1 ? "&lt;0.1" : "≈" + tasks.toLocaleString("en-US", {maximumFractionDigits: 1})) + " coding tasks at budget";
}

function updateUsage(rows) {
  const tokens = $("units").value === "tokens";
  const plan = currentMode !== "api";
  $("usdField").classList.toggle("hidden", tokens || plan);
  $("tokenField").classList.toggle("hidden", !tokens);
  const allowance = plan && !tokens;
  const amount = tokens ? $("tokens").valueAsNumber : $("dollars").valueAsNumber;
  const hours = $("hours").valueAsNumber;
  const valid = (allowance || amount > 0) && hours > 0;
  $("fitsOnly").disabled = !valid;
  for (const r of rows) {
    const u = r.usage;
    r.hourly = u ? (tokens ? u.output : u.taskUSD / r.mult) * 3600 / u.seconds : null;
    const budget = allowance ? r.fees[currentMode] : amount;
    r.duration = r.hourly && budget > 0 ? budget / r.hourly : null;
    r.fits = valid && r.duration != null ? r.duration >= hours : null;
  }
  const included = rows.filter(r => !plan || r.fees[currentMode] != null);
  const population = allowance ? included : rows;
  const timed = population.filter(r => r.usage);
  const covered = timed.length;
  const fits = timed.filter(r => r.fits);
  const source = $("scoreSource").value === "aa" ? market : market[$("scoreSource").value];

  $("scopeCounts").textContent = source.records.length + " API · " + rows.length + " selected · " +
    (plan ? included.length + " on plan · " : "") + population.length + " compared · " + covered + " timed" +
    (valid ? " · " + fits.length + " meet hours" : "");
  const best = [...fits].sort((a,b) => b.score - a.score || a.hourly - b.hourly)[0];
  $("paceResult").innerHTML = valid
    ? (allowance ? "Using each plan’s monthly fee" : `${formatRate(amount / hours)}/h available`) +
      ` · ${fits.length} of ${covered} timed settings fit` +
      (best ? ` · Highest quality within budget · ${nameOf(best)}${extraTag(best)}${billingFlag(best)} (${budgetHours(best)})${best.source ? " · " + sourceLabel(best) : ""}` : "")
    : "Enter a positive budget and active hours.";
  $("paceNote").textContent = (tokens ? "Output only. " : plan ? "Estimated allowance use at full plan utilization. " : "API spend. ") +
    "AA Coding Agent Index. " +
    (covered < rows.length ? (rows.length - covered) + (allowance ? " settings lack timing or plan access. " : " settings lack agent timing. ") : "") +
    "One continuously running agent. Table filters preserve market ranks. The summary, chart and effort grid cover all selected providers.";
  return $("fitsOnly").checked ? fits : rows;
}

function billingFlag(r) {
  return currentMode !== "api" && r.fees[currentMode] == null ? " · Separate API" : "";
}

function phoneEntry(r) {
  const effort = effortLabel(r.effort);
  const star = r.pareto
    ? '<svg class="pareto-star" role="img" aria-label="Pareto efficient"><use href="#paretoStar"/></svg>'
    : "";
  return `
    <details data-setting="${escapeHTML(r.id)}">
      <summary>
        <span class="entry-rank">${r.rank}</span>
        <span class="entry-model">${escapeHTML(r.model)}${extraTag(r)}${billingFlag(r)}${star}</span>
        <span class="entry-value">${showMetric(r)}</span>
        <span class="entry-meta">
          <span><b>${effort}</b><i>·</i>${priceLabel(r.eff_cost)}/${basis()}</span>
          <span class="entry-score">Quality <b>${fmtScore(r.score)}${r.source ? `<small class="origin">${sourceLabel(r)}</small>` : ""}</b></span>
          <span class="entry-usage">${r.usage ? secondaryCost(r) + " · " + budgetHours(r) : "No agent timing"}</span>
        </span>
        <svg class="entry-arrow" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="m5 9 7 7 7-7"/>
        </svg>
      </summary>
      <dl>
        ${r.usage ? `<dt>Agent</dt><dd>${escapeHTML(r.usage.variant)}</dd><dt>Agent ID</dt><dd>${escapeHTML(r.usage.agentId)}</dd><dt>Monthly use</dt><dd>${monthlyUse(r)}</dd>` : ""}
        <dt>Coding task time</dt><dd>${timeLabel(r)}</dd>
        <dt>${byHour ? "Above expected" : "Vs. fit"}</dt><dd>${fmtSigned(r.sae)}</dd>
        <dt>API budget share</dt><dd>${fmtShare(r)}</dd>
        <dt>Released</dt><dd>${escapeHTML(r.released)}</dd>
        <dt>Data</dt><dd><a href="${escapeHTML(r.profile)}" target="_blank" rel="noopener">AA profile</a></dd>
        ${currentMode !== "api" ? `<dt>API price</dt><dd>${fmtCost(r.api_cost)}</dd><dt>Multiplier</dt><dd>${r.mult.toFixed(1)}×</dd>` : ""}
        <dt>Fitted score</dt><dd>${fmtScore(r.expected)}</dd>
        <dt>Pareto efficient</dt><dd>${r.pareto ? "Yes" : "No"}</dd>
        <dt>Provider</dt><dd>${escapeHTML(r.provider)}</dd>
      </dl>
    </details>`;
}

function secondaryCost(r) {
  return byHour && $("units").value === "usd"
    ? fmtCost(r.taskCost / r.mult) + "/coding task" : formatRate(r.hourly) + "/h";
}

function monthlyUse(r) {
  const hours = $("hours").valueAsNumber;
  if (!r.usage || !(hours > 0)) return "";
  const fee = r.fees[currentMode];
  const label = currentMode === "api" ? "" : fee == null ? " · Separate API" :
    " · " + ($("units").value === "usd" ? "allowance equivalent · " : "") + fmtCost(fee) + " fee";
  return formatRate(r.hourly * hours) + "/mo" + label + " · ≈" +
    (hours*3600/r.usage.seconds).toLocaleString("en-US", {maximumFractionDigits:1}) + " attempts at requested hours";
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
  const meta = document.getElementById("tableMeta");
  meta.innerHTML = `<span>Showing </span>${sorted.length} of ${currentRows.length}<span> settings</span>`;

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
    document.getElementById("tableBody").innerHTML =
      `<tr><td colspan="12" style="text-align:center;color:var(--muted);padding:1.25rem;">${emptyMessage}</td></tr>`;
    return;
  }

  document.getElementById("tableBody").innerHTML = sorted.map(r => {
    const parCell = r.pareto ? '<span class="badge b-par">Yes</span>' : '<span class="muted">No</span>';
    return `
      <tr>
        <td class="num">${r.rank}</td>
        <td><a href="${escapeHTML(r.profile)}" target="_blank" rel="noopener"><b>${escapeHTML(r.model)}</b></a>${extraTag(r)}</td>
        <td>${effortLabel(r.effort)}</td>
        <td class="num">${priceLabel(r.eff_cost)}${billingFlag(r)}</td>
        <td class="num">${byHour && $("units").value === "usd" ? fmtCost(r.taskCost/r.mult) : formatRate(r.hourly)}${r.usage ? `<small class="origin"><span title="${escapeHTML(r.usage.variant)} · ${escapeHTML(r.usage.agentId)}">${escapeHTML(r.usage.agent)}</span> · ${timeLabel(r)}</small>` : ""}</td>
        <td class="num">${budgetHours(r)}<small class="origin">${monthlyUse(r)}</small></td>
        <td class="num"><b>${fmtScore(byHour ? r.expected : r.value)}</b></td>
        <td>${parCell}</td>
        <td class="num">${fmtScore(r.score)}${r.source ? `<small class="origin">${sourceLabel(r)}</small>` : ""}</td>
        <td class="num ${r.sae >= 0 ? "pos" : "neg"}" title="Fitted quality ${fmtScore(r.expected)}">${fmtSigned(r.sae)}</td>
        <td class="num">${fmtShare(r)}</td>
        <td>${escapeHTML(r.provider)}</td>
      </tr>
    `;
  }).join("");
}
