// Wire events
$("scoreSource").querySelector('[value="arena"]').disabled = !market.arena;
$("scoreSource").value = market.arena && new URLSearchParams(location.search).get("score") === "arena"
  ? "arena" : "aa";
$("costBasis").value = new URLSearchParams(location.search).get("cost") === "hour" ? "hour" : "task";
function syncScore() {
  if (!location.protocol.startsWith("http")) return;
  const url = new URL(location.href);
  if ($("costBasis").value === "hour") url.searchParams.set("cost", "hour");
  else url.searchParams.delete("cost");
  if ($("scoreSource").value === "arena") url.searchParams.set("score", "arena");
  else url.searchParams.delete("score");
  history.replaceState(null, "", url);
}
$("costBasis").addEventListener("change", () => {
  sortKey = "rank";
  sortDir = "asc";
  syncScore();
  recompute();
});
$("scoreSource").addEventListener("change", () => { syncScore(); recompute(); });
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
    if (TIER_PRESETS[currentMode]) setSliders(TIER_PRESETS[currentMode]);
    recompute();
  });
});

SLIDER_KEYS.forEach(k => {
  document.getElementById("sl_" + k).addEventListener("input", e => {
    document.getElementById("val_" + k).textContent = parseFloat(e.target.value).toFixed(1) + "x";
    recompute();
  });
});

$("extraPlans").addEventListener("change", recompute);
$("budgetCap").addEventListener("input",updateBudget);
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
  $("budgetCap").value = 100;
  $("units").value = "usd";
  $("tokens").value = 10000000;
  $("dollars").value = 200;
  $("hours").value = 160;
  $("fitsOnly").checked = false;
  document.getElementById("paretoOnly").checked = false;
  document.querySelectorAll(".prov-chk").forEach(chk => chk.checked = true);
  document.getElementById("searchBox").value = "";
  sortKey = "rank";
  sortDir = "asc";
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

const requestedTier = "sub" + new URLSearchParams(location.search).get("tier");
const initialMode = Object.hasOwn(TIER_PRESETS, requestedTier) ? requestedTier : "api";
document.querySelector('[data-mode="' + initialMode + '"]').click();
