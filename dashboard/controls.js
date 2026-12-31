// Wire events
const customSubs = {};
$("scoreSource").querySelector('[value="arena"]').disabled = !market.arena;
$("scoreSource").querySelector('[value="measured"]').disabled = !market.measured;
const requestedScore = new URLSearchParams(location.search).get("score");
$("scoreSource").value = ["arena", "measured"].includes(requestedScore) && market[requestedScore]
  ? requestedScore : "aa";
$("costBasis").value = new URLSearchParams(location.search).get("cost") === "hour" ? "hour" : "task";
function syncScore() {
  if (!location.protocol.startsWith("http")) return;
  const url = new URL(location.href);
  if ($("costBasis").value === "hour") url.searchParams.set("cost", "hour");
  else url.searchParams.delete("cost");
  if ($("scoreSource").value !== "aa") url.searchParams.set("score", $("scoreSource").value);
  else url.searchParams.delete("score");
  history.replaceState(null, "", url);
}
$("costBasis").addEventListener("change", () => {
  sortKey = "rank";
  sortDir = "asc";
  syncScore();
  recompute();
});
$("scoreSource").addEventListener("change", () => { recompute(); syncScore(); });
document.querySelectorAll(".mode-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".mode-btn").forEach(b => {
      b.classList.toggle("active", b === btn);
      b.setAttribute("aria-pressed", String(b === btn));
    });
    currentMode = btn.dataset.mode;
    if (location.protocol.startsWith("http")) {
      const url = new URL(location.href);
      if (currentMode === "api") url.searchParams.delete("tier");
      else url.searchParams.set("tier",currentMode.slice(3));
      history.replaceState(null, "", url);
    }
    document.getElementById("subControls").classList.toggle("hidden", !currentMode.startsWith("sub"));
    if (TIER_PRESETS[currentMode]) setSliders({...TIER_PRESETS[currentMode], ...customSubs[currentMode]});
    recompute();
  });
});

// Custom allowances stay with their tier until it is reset.
SLIDER_KEYS.forEach(k => {
  document.getElementById("sl_" + k).addEventListener("input", e => {
    document.getElementById("val_" + k).textContent = parseFloat(e.target.value).toFixed(1) + "x";
    (customSubs[currentMode] ??= {})[k] = parseFloat(e.target.value);
    recompute();
  });
});

$("extraPlans").addEventListener("change", recompute);
$("budgetCap").addEventListener("input", () => {
  $("budgetDollars").value = sliderToDollars(Number($("budgetCap").value));
  budgetTouched = true;
  updateBudget(true);
  redraw?.();
});
$("budgetDollars").addEventListener("input", () => { budgetTouched = true; updateBudget(); redraw?.(); });
for (const id of ["budget_task", "budget_month"]) $(id).addEventListener("change", () => { showBudgetMode(); renderTable(); redraw?.(); });
$("showMore").addEventListener("click", showMore);
for (const key of OPTIONAL_COLUMNS) $("col_" + key).addEventListener("change", fitTable);
document.addEventListener("click", e => { if (!$("columns").contains(e.target)) $("columns").open = false; });
document.addEventListener("keydown", e => {
  if (e.key !== "Escape" || !$("columns").open) return;
  $("columns").open = false;
  $("columns").querySelector("summary").focus();
});
let resizing;
window.addEventListener("resize", () => {
  clearTimeout(resizing);
  resizing = setTimeout(() => { fitTable(); redraw?.(); }, 150);
});
narrow.addEventListener("change", () => applyLimit($("tableBody").querySelector(".empty") ? 0 : $("tableBody").children.length));
window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => redraw?.());
for (const id of ["units", "dollars", "tokens", "hours", "fitsOnly"]) {
  $(id).addEventListener("input", renderTable);
}
const showMethod = () => { if (location.hash === "#method") $("method").open = true; };
window.addEventListener("hashchange", showMethod);
document.querySelector('a[href="#method"]').addEventListener("click", () => $("method").open = true);
showMethod();
document.getElementById("paretoOnly").addEventListener("change", renderTable);
document.querySelectorAll(".prov-chk").forEach(chk => chk.addEventListener("change", recompute));
document.getElementById("searchBox").addEventListener("input", renderTable);
const info = document.querySelector(".ranking-info");
info.addEventListener("click", () => {
  info.setAttribute("aria-expanded", info.getAttribute("aria-expanded") === "false" ? "true" : "false");
});
const phoneSort = document.getElementById("phoneSort");
phoneSort.addEventListener("change", () => toggleSort(phoneSort.value));
document.getElementById("reverseSort").addEventListener("click", () => toggleSort(sortKey));
document.querySelectorAll("th.sortable").forEach(th => {
  phoneSort.add(new Option(th.textContent.trim(), th.dataset.sort));
  th.addEventListener("click", () => toggleSort(th.dataset.sort));
  th.addEventListener("keydown", e => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      toggleSort(th.dataset.sort);
    }
  });
});

document.getElementById("resetBtn").addEventListener("click", () => {
  $("scoreSource").value = "aa";
  $("costBasis").value = "task";
  syncScore();
  $("extraPlans").checked = false;
  budgetTouched = false;
  $("budget_task").checked = true;
  $("units").value = "usd";
  $("tokens").value = 10000000;
  $("dollars").value = 200;
  $("hours").value = 160;
  $("fitsOnly").checked = false;
  document.getElementById("paretoOnly").checked = false;
  for (const key of OPTIONAL_COLUMNS) $("col_" + key).checked = false;
  rowLimit = 0;
  document.querySelectorAll(".prov-chk").forEach(chk => chk.checked = true);
  document.getElementById("searchBox").value = "";
  sortKey = "rank";
  sortDir = "asc";
  delete customSubs[currentMode];
  if (TIER_PRESETS[currentMode]) {
    setSliders(TIER_PRESETS[currentMode]);
  } else {
    setSliders(TIER_PRESETS[defaultTier]);
  }
  recompute();
});

// The ranking is usable while the CDN is pending. Plot the latest selection on arrival.
if (!window.Plotly) $("plotly-script").addEventListener("load", () => {
  if (window.Plotly) recompute();
}, {once: true});

// Link only on explicit request. Slider keys come from the full release set, independent of rank.
const groupKeys = Object.fromEntries(SLIDER_KEYS.map(key => [key,
  [...new Set(market.records.filter(r => r.family === key).map(r => r.model))].sort().join("|")]));
const scenarioFields = ["units","tokens","hours","dollars","budgetDollars","budget_month","searchBox","extraPlans","fitsOnly","paretoOnly",
  ...OPTIONAL_COLUMNS.map(key => "col_" + key)];
function scenarioLink() {
  const url = new URL(location.href);
  const query = new URLSearchParams({score:$("scoreSource").value, cost:basis()});
  if (currentMode !== "api") {
    query.set("tier", currentMode.slice(3));
    for (const key of SLIDER_KEYS) {
      const input = $("sl_" + key);
      if (!input.disabled && Number(input.value) !== TIER_PRESETS[currentMode][key])
        query.set("mult." + groupKeys[key],input.value);
    }
  }
  query.set("providers",[...document.querySelectorAll(".prov-chk:checked")].map(el => el.value).join(","));
  for (const id of scenarioFields) {
    const el = $(id);
    if (id === "budgetDollars" && !budgetTouched) continue;
    query.set(id,["checkbox","radio"].includes(el.type) ? Number(el.checked) : el.value);
  }
  url.search = query;
  return url.href;
}

function restoreScenario(params) {
  if (!params.has("providers")) return;
  const providers = params.get("providers").split(",");
  document.querySelectorAll(".prov-chk").forEach(el => el.checked = providers.includes(el.value));
  for (const id of scenarioFields) {
    if (!params.has(id)) continue;
    const el = $(id), value = params.get(id);
    if (["checkbox","radio"].includes(el.type)) el.checked = value === "1";
    else if (id !== "units" || ["usd","tokens"].includes(value)) el.value = value;
  }
  budgetTouched = params.has("budgetDollars");
  if (currentMode !== "api") {
    for (const key of SLIDER_KEYS) {
      const input = $("sl_"+key), raw = params.get("mult."+groupKeys[key]);
      if (!raw || input.disabled || !Number.isFinite(Number(raw))) continue;
      input.value = raw;
      (customSubs[currentMode] ??= {})[key] = Number(input.value);
      $("val_"+key).textContent = Number(input.value).toFixed(1)+"x";
    }
  }
  recompute();
}
$("shareBtn").addEventListener("click", () => {
  $("sharePanel").classList.remove("hidden");
  $("scenarioUrl").value = scenarioLink();
  $("shareHint").textContent = location.protocol === "file:" ? "Local link for this computer. Select and copy to save it." : "Select and copy this link to share the current settings.";
  $("scenarioUrl").select();
});
function clearSharedState() {
  $("sharePanel").classList.add("hidden");
  if (!location.protocol.startsWith("http")) return;
  const url = new URL(location.href);
  if (!url.searchParams.has("providers")) return;
  for (const key of [...url.searchParams.keys()]) {
    if (key.startsWith("mult.") || key === "providers" || scenarioFields.includes(key)) url.searchParams.delete(key);
  }
  history.replaceState(null,"",url);
}
document.addEventListener("input", clearSharedState);
const initialParams = new URLSearchParams(location.search);
const requestedTier = "sub" + new URLSearchParams(location.search).get("tier");
const initialMode = Object.hasOwn(TIER_PRESETS, requestedTier) ? requestedTier : "api";
document.querySelector('[data-mode="' + initialMode + '"]').click();
restoreScenario(initialParams);
document.querySelectorAll(".mode-btn,#resetBtn").forEach(btn => btn.addEventListener("click",clearSharedState));
syncScore();
