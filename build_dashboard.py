"""Build the interactive explorer from the same point inputs as the workbooks."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from analyze import (
    MIN_WIN_RATE,
    active_cohort,
    fit_imputation_model,
    load_merged_dataset,
)
from analyze_subscriptions import SUBSIDY_PATH, TIERS, match_subsidy

ROOT = Path(__file__).resolve().parent
OUT_HTML = ROOT / "docs" / "index.html"


def classify_family(model: str, provider: str) -> str:
    if model.startswith("Claude Fable"):
        return "claude_fable"
    if model.startswith("Claude Opus"):
        return "claude_opus"
    if model.startswith("Claude Sonnet"):
        return "claude_sonnet"
    if model.startswith("Claude Haiku"):
        return "claude_haiku"
    if model.startswith("Gemini 4 Carbon"):
        return "gemini_carbon"
    if provider == "Google":
        return "gemini_std"
    if model.startswith("GPT-6.3 Astra"):
        return "openai_astra63"
    if provider == "OpenAI":
        return "openai_std"
    if provider == "Muse":
        return "muse"
    return "other"


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    df_all, _ = fit_imputation_model(load_merged_dataset(), verbose=False)
    df, elo_cutoff = active_cohort(df_all)
    y_min = int(np.floor(elo_cutoff)) - 12
    y_max = int(np.ceil(df["Arena Score"].max())) + 34
    sub_rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
    presets = {f"sub{tier}": {} for tier in TIERS}
    families = {}
    records = []
    for _, r in df.iterrows():
        prov = str(r["Provider"])
        model = str(r["Model"])
        family = classify_family(model, prov)
        if r.PGrp != "Other":
            rule = match_subsidy(model, sub_rules)
            families.setdefault(family, set()).add(model)
            for tier in TIERS:
                multiple = float(rule[f"Sub_Mult_{tier}"])
                if presets[f"sub{tier}"].setdefault(family, multiple) != multiple:
                    raise ValueError(f"Conflicting subscription prices in {family}")
        records.append(
            {
                "model": model,
                "provider": prov,
                "pgrp": prov if prov in ("Anthropic", "Google", "OpenAI") else "Other",
                "family": family,
                "effort": str(r["Effort"]),
                "api_cost": float(r["Arena Cost"]),
                "score": float(r["Arena Score"]),
                "cost_source": str(r["Cost Source"]),
                "source": str(r["Source"]),
            }
        )

    sliders = []
    for family, models in families.items():
        multiple = presets["sub100"][family]
        title = " / ".join(sorted(models))
        sliders.append(f"""
        <div class="slider-item">
          <label for="sl_{family}">{title} <span id="val_{family}">{multiple:.1f}x</span></label>
          <input type="range" id="sl_{family}" min="1" max="80" step="0.1" value="{multiple}" />
        </div>""")
    slider_html = "".join(sliders).lstrip("\n")
    data_json = json.dumps(records, allow_nan=False)
    tier_json = json.dumps(presets, allow_nan=False)
    n_total = len(records)
    n_obs = sum(1 for r in records if r["source"] == r["cost_source"] == "Observed")
    n_obs_sub = sum(
        1 for r in records if r["source"] == r["cost_source"] == "Observed" and r["pgrp"] != "Other"
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Tokenomics — Interactive LLM Value Explorer</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230f172a'/%3E%3Cpath d='M6 24L12 14L19 11L26 9' fill='none' stroke='%235eead4' stroke-width='3' stroke-linecap='round'/%3E%3C/svg%3E" />
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {{
      --bg: #f8fafc;
      --card: #ffffff;
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #64748b;
      --accent: #0f766e;
      --anth: #d95f02;
      --goog: #1b78d0;
      --oai: #1b9e77;
      --oth: #7570b3;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.45;
    }}
    header {{
      background: #0f172a;
      color: #f8fafc;
      padding: 1.25rem 1.5rem;
      border-bottom: 1px solid #1e293b;
    }}
    header .wrap {{
      max-width: 1380px;
      margin: 0 auto;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.75rem;
    }}
    header h1 {{ margin: 0; font-size: 1.35rem; letter-spacing: -0.02em; }}
    header p {{ margin: 0.2rem 0 0; color: #94a3b8; font-size: 0.9rem; }}
    header a {{
      color: #5eead4;
      text-decoration: none;
      font-weight: 600;
      font-size: 0.88rem;
      margin-left: 1rem;
    }}
    header a:hover {{ text-decoration: underline; }}
    main {{ max-width: 1380px; margin: 1.25rem auto 3rem; padding: 0 1.25rem; }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1rem 1.2rem;
      box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
      margin-bottom: 1rem;
    }}
    .mode-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      align-items: center;
      justify-content: space-between;
    }}
    .btn-group {{ display: flex; flex-wrap: wrap; gap: 0.4rem; }}
    .mode-btn {{
      border: 1px solid var(--border);
      background: #f1f5f9;
      color: var(--text);
      padding: 0.48rem 0.85rem;
      border-radius: 8px;
      font-weight: 600;
      font-size: 0.85rem;
      cursor: pointer;
      transition: all 0.15s;
    }}
    .mode-btn:hover {{ background: #e2e8f0; }}
    .mode-btn.active {{
      background: #0f172a;
      color: #ffffff;
      border-color: #0f172a;
    }}
    .reset-btn {{
      border: 1px solid #cbd5e1;
      background: #ffffff;
      color: #334155;
      padding: 0.42rem 0.78rem;
      border-radius: 8px;
      font-weight: 600;
      font-size: 0.82rem;
      cursor: pointer;
      transition: all 0.15s;
    }}
    .reset-btn:hover {{ background: #f1f5f9; border-color: #94a3b8; color: #0f172a; }}
    .toggles {{ display: flex; flex-wrap: wrap; gap: 0.9rem; align-items: center; font-size: 0.86rem; }}
    .toggles label {{ display: inline-flex; align-items: center; gap: 0.35rem; cursor: pointer; }}
    .sliders-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 0.75rem 1.2rem;
      margin-top: 0.9rem;
      padding-top: 0.9rem;
      border-top: 1px solid var(--border);
    }}
    .slider-item label {{
      display: flex;
      justify-content: space-between;
      font-size: 0.82rem;
      font-weight: 600;
      color: #334155;
      margin-bottom: 0.2rem;
    }}
    .slider-item input[type="range"] {{ width: 100%; accent-color: var(--accent); }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 0.85rem;
      margin-bottom: 1rem;
    }}
    .kpi {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.85rem 1rem;
    }}
    .kpi .k-label {{ font-size: 0.76rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); font-weight: 700; }}
    .kpi .k-val {{ font-size: 1.22rem; font-weight: 700; margin-top: 0.2rem; color: var(--text); }}
    .kpi .k-sub {{ font-size: 0.8rem; color: var(--muted); margin-top: 0.12rem; }}
    #chart {{ width: 100%; height: 575px; }}
    .table-head {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      margin-bottom: 0.75rem;
    }}
    .table-sub {{
      line-height: 1.5;
      font-size: 0.8rem;
      color: var(--muted);
      margin-top: 0.15rem;
    }}
    .table-head input {{
      padding: 0.45rem 0.75rem;
      border: 1px solid var(--border);
      border-radius: 8px;
      font-size: 0.86rem;
      min-width: 240px;
    }}
    .table-filters {{ display: flex; align-items: center; flex-wrap: wrap; gap: 1rem; font-size: .86rem; }}
    .table-filters label {{ display: flex; align-items: center; gap: .4rem; }}
    .table-filters input[type=checkbox] {{ min-width: auto; width: auto; }}
    .slider-item label span {{ margin-left: .75rem; }}
    @media (max-width: 620px) {{
      main {{ padding: 0 .7rem; }}
      .card {{ padding: .8rem; }}
      .table-head input[type=search], .table-filters {{ width: 100%; min-width: 0; }}
      .table-filters {{ gap: .6rem; }}
      .table-wrap td {{ font-size: .78rem; }}
      .table-wrap th {{ font-size: .76rem; }}
      .table-wrap th, .table-wrap td {{ padding: .5rem .35rem; }}
    }}
    .table-wrap {{ overflow-x: auto; max-height: 520px; overflow-y: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; }}
    th, td {{ padding: 0.5rem 0.6rem; text-align: left; border-bottom: 1px solid #f1f5f9; white-space: nowrap; }}
    th {{ position: sticky; top: 0; background: #0f172a; color: #ffffff; font-weight: 600; z-index: 2; }}
    th.sortable {{
      cursor: pointer;
      user-select: none;
      transition: background 0.12s;
    }}
    th.sortable:hover {{ background: #1e293b; }}
    th.sortable:focus-visible {{ outline: 2px solid #5eead4; outline-offset: -2px; }}
    th.sortable.sort-active {{
      background: #1e293b;
      box-shadow: inset 0 -2px 0 #5eead4;
    }}
    th.sortable .sort-ind {{
      display: inline-flex;
      flex-direction: column;
      vertical-align: middle;
      margin-left: 0.35rem;
      gap: 2px;
      position: relative;
      top: -1px;
    }}
    th.sortable .sort-ind::before,
    th.sortable .sort-ind::after {{
      content: "";
      display: block;
      width: 0;
      height: 0;
      border-left: 3.5px solid transparent;
      border-right: 3.5px solid transparent;
      opacity: 0.35;
      transition: opacity 0.12s, border-color 0.12s;
    }}
    th.sortable .sort-ind::before {{ border-bottom: 4.5px solid #cbd5e1; }}
    th.sortable .sort-ind::after {{ border-top: 4.5px solid #cbd5e1; }}
    th.sortable:hover .sort-ind::before,
    th.sortable:hover .sort-ind::after {{ opacity: 0.7; }}
    th.sortable.sort-asc .sort-ind::before {{ opacity: 1; border-bottom-color: #5eead4; }}
    th.sortable.sort-asc .sort-ind::after {{ opacity: 0.2; }}
    th.sortable.sort-desc .sort-ind::after {{ opacity: 1; border-top-color: #5eead4; }}
    th.sortable.sort-desc .sort-ind::before {{ opacity: 0.2; }}
    tr:hover td {{ background: #f8fafc; }}
    .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .pos {{ color: #0f766e; font-weight: 700; }}
    .neg {{ color: #be123c; font-weight: 600; }}
    .muted {{ color: var(--muted); }}
    .badge {{
      display: inline-block;
      padding: 0.12rem 0.45rem;
      border-radius: 999px;
      font-size: 0.74rem;
      font-weight: 600;
    }}
    .b-par {{ background: #ccfbf1; color: #115e59; }}
    .b-obs {{ background: #e0f2fe; color: #075985; }}
    .b-est {{ background: #f1f5f9; color: #475569; }}
    .hidden {{ display: none !important; }}
    .phone-sort {{ display: none; }}
    @media (max-width: 720px) {{
      .table-wrap {{ max-height: none; overflow: visible; }}
      .phone-sort {{ display: flex; align-items: center; gap: .5rem; margin-bottom: .7rem; font-size: .84rem; }}
      .phone-sort select, .phone-sort button {{ border: 1px solid #cbd5e1; border-radius: .4rem; background: white; padding: .45rem; color: var(--text); }}
      .phone-sort select {{ flex: 1; }}
      .phone-sort button {{ width: 2.6rem; }}
      .table-wrap thead {{ position: absolute; clip-path: inset(50%); width: 1px; height: 1px; overflow: hidden; }}
      .table-wrap table, .table-wrap tbody {{ display: block; }}
      .table-wrap tr {{ display: grid; grid-template-columns: 1.7rem minmax(0,1fr) auto auto;
                        align-items: baseline; gap: .35rem .5rem; padding: .85rem 0; border-top: 1px solid var(--border); }}
      .table-wrap td {{ padding: 0; border: none; font-size: .79rem; white-space: normal; }}
      .table-wrap td:nth-child(1) {{ grid-area: 1 / 1; color: var(--muted); text-align: left; }}
      .table-wrap td:nth-child(2) {{ grid-area: 1 / 2 / 2 / 4; font-size: .93rem; }}
      .table-wrap td:nth-child(3) {{ grid-area: 2 / 2; font-weight: 600; }}
      .table-wrap td:nth-child(4) {{ grid-area: 2 / 3; }}
      .table-wrap td:nth-child(5) {{ grid-area: 1 / 4; font-size: .92rem; }}
      .table-wrap td:nth-child(5)::after {{ content: " Elo"; font-size: .7rem; }}
      .table-wrap td:nth-child(6) {{ grid-area: 3 / 4; text-align: right; }}
      .table-wrap td:nth-child(6)::before {{ content: "Pareto "; color: var(--muted); }}
      .table-wrap td:nth-child(7) {{ grid-area: 2 / 4; }}
      .table-wrap td:nth-child(7)::after {{ content: " Elo"; }}
      .table-wrap td:nth-child(8) {{ grid-area: 3 / 2 / 4 / 4; text-align: left; color: var(--muted); }}
      .table-wrap td:nth-child(8)::before {{ content: "Fitted Elo "; }}
      .table-wrap td:nth-child(9) {{ grid-area: 4 / 2 / 5 / 4; }}
      .table-wrap td:nth-child(9)::before {{ content: "Score "; color: var(--muted); }}
      .table-wrap td:nth-child(10) {{ grid-area: 5 / 2 / 6 / 4; color: var(--muted); }}
      .table-wrap td:nth-child(10)::before {{ content: "API cost "; }}
      .table-wrap td:nth-child(11) {{ grid-area: 4 / 4; text-align: right; color: var(--muted); }}
      .table-wrap td[colspan] {{ grid-column: 1 / -1; }}
    }}
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <div>
        <h1>Tokenomics · Model value explorer</h1>
        <p>{n_total} settings at ≥{elo_cutoff:.1f} Elo (≥{MIN_WIN_RATE * 100:.0f}% win rate vs. the leader). Estimated scores use 50% Briefcase Analytical Quality Elo and 50% Presentation Elo.</p>
      </div>
      <div>
        <a href="https://github.com/masonpetrosky/tokenomics" target="_blank">GitHub Repo</a>
        <a href="https://github.com/masonpetrosky/tokenomics/blob/main/SUBSCRIPTIONS.md" target="_blank">Subscriptions Report</a>
      </div>
    </div>
  </header>

  <main>
    <section class="card">
      <div class="mode-bar">
        <div class="btn-group" id="modeButtons">
          <button class="mode-btn active" data-mode="api">API Pricing (All {n_total})</button>
          <button class="mode-btn" data-mode="sub20">Sub: $20/mo</button>
          <button class="mode-btn" data-mode="sub100">Sub: $100/mo</button>
          <button class="mode-btn" data-mode="sub200">Sub: $200/mo</button>
        </div>
        <div class="toggles">
          <label><input type="checkbox" id="obsOnly" /> <span id="obsOnlyLabel">Observed Only (n={n_obs})</span></label>
          <label><input type="checkbox" class="prov-chk" value="Anthropic" checked /> Anthropic</label>
          <label><input type="checkbox" class="prov-chk" value="Google" checked /> Google</label>
          <label><input type="checkbox" class="prov-chk" value="OpenAI" checked /> OpenAI</label>
          <label id="otherProvWrap"><input type="checkbox" class="prov-chk" value="Other" checked /> Other</label>
          <button class="reset-btn" id="resetBtn" type="button">Reset to Defaults</button>
        </div>
      </div>

      <div id="subControls" class="sliders-grid hidden">
{slider_html}
      </div>
    </section>

    <section class="kpis">
      <div class="kpi">
        <div class="k-label">Best value</div>
        <div class="k-val" id="kpiTopModel">—</div>
        <div class="k-sub" id="kpiTopSub">—</div>
      </div>
      <div class="kpi">
        <div class="k-label">Highest Arena score</div>
        <div class="k-val" id="kpiScore">—</div>
        <div class="k-sub" id="kpiScoreSub">—</div>
      </div>
      <div class="kpi">
        <div class="k-label">Pareto frontier</div>
        <div class="k-val" id="kpiPareto">—</div>
        <div class="k-sub" id="kpiCountSub">—</div>
      </div>
      <div class="kpi">
        <div class="k-label">Best provider by mean value</div>
        <div class="k-val" id="kpiProv">—</div>
        <div class="k-sub" id="kpiProvSub">—</div>
      </div>
    </section>

    <section class="card">
      <div id="chart"></div>
    </section>

    <section class="card">
      <div class="table-head">
        <div>
          <h3 style="margin:0;font-size:1.05rem;">Value ranking</h3>
          <div class="table-sub" id="tableMeta">Click any column header to sort</div>
        </div>
        <div class="table-filters">
          <label><input type="checkbox" id="paretoOnly" /> Pareto only</label>
          <input type="search" aria-label="Search settings" id="searchBox" placeholder="Model, provider or effort" />
        </div>
      </div>
      <p class="table-sub">Value is Arena Elo minus the fitted score at that cost. A setting is Pareto efficient if no alternative costs less for equal or better quality, or scores higher for the same price. Search and the Pareto filter keep the original ranks.</p>
      <div class="phone-sort">
        <label for="phoneSort">Sort by</label>
        <select id="phoneSort"></select>
        <button type="button" id="reverseSort" aria-label="Reverse sort order"></button>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th class="num sortable" data-sort="rank" tabindex="0" aria-sort="ascending">Rank<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="model" tabindex="0" aria-sort="none">Model<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="effort" tabindex="0" aria-sort="none">Effort<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="eff_cost" tabindex="0" aria-sort="none">Effective Cost<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="sae" tabindex="0" aria-sort="none">Value (Elo)<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="pareto" tabindex="0" aria-sort="none">Pareto<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="score" tabindex="0" aria-sort="none">Arena Score<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="expected" tabindex="0" aria-sort="none">Fitted Elo<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="source" tabindex="0" aria-sort="none">Score source<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="cost_source" tabindex="0" aria-sort="none">API cost source<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="provider" tabindex="0" aria-sort="none">Provider<span class="sort-ind" aria-hidden="true"></span></th>
            </tr>
          </thead>
          <tbody id="tableBody"></tbody>
        </table>
      </div>
    </section>
  </main>

  <script>
    const RAW_DATA = {data_json};
    const COLORS = {{ Anthropic: "#D95F02", Google: "#1B78D0", OpenAI: "#1B9E77", Other: "#7570B3" }};
    const TIER_PRESETS = {tier_json};
    const SLIDER_KEYS = Object.keys(TIER_PRESETS.sub100);
    const N_OBS_API = {n_obs};
    const N_OBS_SUB = {n_obs_sub};

    const EFFORT_ORDER = {{
      "none given": 0,
      "non-reasoning": 1,
      "low": 2,
      "medium": 3,
      "high": 4,
      "xhigh": 5,
      "max": 6,
      "persistent": 7,
    }};
    const SOURCE_ORDER = {{
      "Extrapolated": 0,
      "Interpolated": 1,
      "Observed": 2,
    }};
    const DEFAULT_SORT_DIR = {{
      rank: "asc",
      model: "asc",
      provider: "asc",
      effort: "desc",
      eff_cost: "asc",
      score: "desc",
      expected: "desc",
      sae: "desc",
      source: "desc",
      cost_source: "desc",
      pareto: "desc",
    }};

    let currentMode = "api";
    let currentRows = [];
    let sortKey = "rank";
    let sortDir = "asc";

    function getSliderSubs() {{
      const out = {{ other: 1.0 }};
      SLIDER_KEYS.forEach(k => {{
        out[k] = parseFloat(document.getElementById("sl_" + k).value);
      }});
      return out;
    }}

    function setSliders(preset) {{
      Object.entries(preset).forEach(([k, v]) => {{
        const el = document.getElementById("sl_" + k);
        if (el) {{
          el.value = v;
          document.getElementById("val_" + k).textContent = v.toFixed(1) + "x";
        }}
      }});
    }}

    function aiccGauss(rss, n, kReg) {{
      const k = kReg + 1; // include residual variance sigma^2 (Burnham & Anderson)
      const mse = Math.max(rss / n, 1e-12);
      const aic = n * Math.log(mse) + 2 * k;
      if (n - k - 1 <= 0) return Infinity;
      return aic + (2 * k * (k + 1)) / (n - k - 1);
    }}

    function olsFromFeature(zs, ys) {{
      const n = ys.length;
      const zMean = zs.reduce((a, b) => a + b, 0) / n;
      const yMean = ys.reduce((a, b) => a + b, 0) / n;
      let num = 0, den = 0;
      for (let i = 0; i < n; i++) {{
        const dz = zs[i] - zMean;
        num += dz * (ys[i] - yMean);
        den += dz * dz;
      }}
      if (den <= 1e-18) return {{ a: 0, b: 0, rss: Infinity }};
      const b = num / den;
      if (b <= 0) return {{ a: 0, b: 0, rss: Infinity }};
      const a = yMean - b * zMean;
      let rss = 0;
      for (let i = 0; i < n; i++) {{
        const err = ys[i] - (a + b * zs[i]);
        rss += err * err;
      }}
      return {{ a, b, rss }};
    }}

    function minimize1D(fn, lo, hi, steps = 150) {{
      let bestX = lo, bestVal = Infinity;
      for (let i = 0; i <= steps; i++) {{
        const x = lo + (i / steps) * (hi - lo);
        const v = fn(x);
        if (v < bestVal) {{ bestVal = v; bestX = x; }}
      }}
      const h = (hi - lo) / steps;
      let a = Math.max(lo, bestX - h), b = Math.min(hi, bestX + h);
      const phi = (Math.sqrt(5) - 1) / 2;
      let c = b - phi * (b - a), d = a + phi * (b - a);
      let fc = fn(c), fd = fn(d);
      for (let iter = 0; iter < 28; iter++) {{
        if (fc < fd) {{
          b = d; d = c; fd = fc; c = b - phi * (b - a); fc = fn(c);
        }} else {{
          a = c; c = d; fc = fd; d = a + phi * (b - a); fd = fn(d);
        }}
      }}
      return (a + b) / 2;
    }}

    function medianVal(arr) {{
      const s = [...arr].sort((a, b) => a - b);
      const mid = Math.floor(s.length / 2);
      return s.length % 2 ? s[mid] : 0.5 * (s[mid - 1] + s[mid]);
    }}

    function fitAkaikeFrontier(paretoRows) {{
      // Akaike-weighted (AICc) convex combination of strictly increasing,
      // strictly concave families (matching frontier.py):
      // Semi-Log (k=2), Box-Cox Power Law (k=3, p in [0.0, 0.25]), Shifted Log (k=3)
      const xs = paretoRows.map(r => r.eff_cost);
      const lxs = xs.map(x => Math.log(x));
      const ys = paretoRows.map(r => r.score);
      const n = ys.length;


      if (n === 1) return {{ predict: () => ys[0] }};
      const slOls = olsFromFeature(lxs, ys);
      const semiCand = {{
        aicc: aiccGauss(slOls.rss, n, 2),
        predict: c => slOls.a + slOls.b * Math.log(c),
      }};
      if (n <= 5) return semiCand;

      const bcFeat = (c, p) => Math.abs(p) < 1e-5 ? Math.log(c) : (Math.pow(c, p) - 1) / p;
      const pOpt = minimize1D(p => olsFromFeature(xs.map(x => bcFeat(x, p)), ys).rss, 0.0, 0.25, 150);
      const bcOls = olsFromFeature(xs.map(x => bcFeat(x, pOpt)), ys);
      const bcCand = {{
        aicc: aiccGauss(bcOls.rss, n, 3),
        predict: c => bcOls.a + bcOls.b * bcFeat(c, pOpt),
      }};

      const minX = Math.min(...xs), medX = medianVal(xs);
      const sLo = minX * 1e-4;
      const sHi = Math.max(medX * 0.5, minX * 10.0);
      const lsOpt = minimize1D(ls => {{
        const s = Math.exp(ls);
        return olsFromFeature(xs.map(x => Math.log(x + s)), ys).rss;
      }}, Math.log(sLo), Math.log(sHi), 150);
      const sOpt = Math.exp(lsOpt);
      const shOls = olsFromFeature(xs.map(x => Math.log(x + sOpt)), ys);
      const shCand = {{
        aicc: aiccGauss(shOls.rss, n, 3),
        predict: c => shOls.a + shOls.b * Math.log(c + sOpt),
      }};

      const cands = [semiCand, bcCand, shCand];
      const finite = cands.map(c => c.aicc).filter(v => Number.isFinite(v));
      const minA = finite.length ? Math.min(...finite) : 0;
      const rawW = cands.map(c => Number.isFinite(c.aicc) ? Math.exp(-0.5 * Math.min(c.aicc - minA, 500)) : 0);
      const sumW = rawW.reduce((a, b) => a + b, 0) || 1;
      const weights = rawW.map(w => w / sumW);

      const predict = c => weights[0] * semiCand.predict(c) + weights[1] * bcCand.predict(c) + weights[2] * shCand.predict(c);
      return {{ predict }};
    }}

    function recompute() {{
      const obsOnly = document.getElementById("obsOnly").checked;
      const activeProvs = new Set(
        Array.from(document.querySelectorAll(".prov-chk:checked")).map(c => c.value)
      );
      const isSub = currentMode.startsWith("sub");
      document.getElementById("obsOnlyLabel").textContent = `Observed Only (n=${{isSub ? N_OBS_SUB : N_OBS_API}})`;
      document.getElementById("otherProvWrap").classList.toggle("hidden", isSub || !RAW_DATA.some(r => r.pgrp === "Other"));
      const subs = getSliderSubs();
      let rows = RAW_DATA.filter(r => {{
        if (obsOnly && (r.source !== "Observed" || r.cost_source !== "Observed")) return false;
        if (!activeProvs.has(r.pgrp)) return false;
        if (isSub && r.pgrp === "Other") return false;
        return true;
      }}).map(r => {{
        const mult = isSub ? subs[r.family] : 1;
        return {{ ...r, eff_cost: r.api_cost / mult, mult }};
      }});

      if (rows.length === 0) {{
        currentRows = [];
        document.getElementById("kpiTopModel").textContent = "—";
        document.getElementById("kpiTopSub").textContent = "Select at least one provider";
        document.getElementById("kpiScore").textContent = "—";
        document.getElementById("kpiScoreSub").textContent = "No configurations displayed";
        document.getElementById("kpiPareto").textContent = "0 configs";
        document.getElementById("kpiCountSub").textContent = "out of 0 displayed";
        document.getElementById("kpiProv").textContent = "—";
        document.getElementById("kpiProvSub").textContent = "—";
        Plotly.newPlot("chart", [], {{
          xaxis: {{ type: "log", title: isSub ? "Subscription cost per task (USD, log scale)" : "API cost per task (USD, log scale)", gridcolor: "#e2e8f0", tickprefix: "$" }},
          yaxis: {{ title: "Arena Score (Elo)", gridcolor: "#e2e8f0", range: [{y_min}, {y_max}] }},
          margin: {{ l: 64, r: 24, t: 20, b: 56 }},
          paper_bgcolor: "#ffffff",
          plot_bgcolor: "#ffffff",
        }}, {{ responsive: true, displaylogo: false }});
        renderTable();
        return;
      }}

      // Only the efficient set determines the fitted curve, including in filtered views.
      rows.forEach(r => {{
        r.pareto = !rows.some(t =>
          (t.eff_cost < r.eff_cost && t.score >= r.score) ||
          (t.eff_cost === r.eff_cost && t.score > r.score)
        );
      }});
      const efficient = rows.filter(r => r.pareto).sort((a, b) => a.eff_cost - b.eff_cost);
      const paretoRows = efficient.filter((r, i) => !i || r.eff_cost !== efficient[i-1].eff_cost);
      const fit = fitAkaikeFrontier(paretoRows);
      rows.forEach(r => {{
        r.expected = fit.predict(r.eff_cost);
        r.sae = r.score - r.expected;
      }});
      const minC = Math.min(...rows.map(r => r.eff_cost)) * 0.8;
      const maxC = Math.max(...rows.map(r => r.eff_cost)) * 1.25;
      const gridX = Array.from({{length: 111}}, (_, i) => minC * (maxC / minC) ** (i / 110));
      const gridY = gridX.map(fit.predict);

      rows.sort((a, b) => b.sae - a.sae);
      rows.forEach((r, idx) => r.rank = idx + 1);
      currentRows = rows;

      if (rows.length > 0) {{
        const top = rows[0];
        document.getElementById("kpiTopModel").textContent = `${{top.model}} (${{top.effort}})`;
        document.getElementById("kpiTopSub").textContent = `${{fmtSigned(top.sae)}} Elo vs. frontier • ${{top.source}}`;
        const best = paretoRows[paretoRows.length - 1];
        document.getElementById("kpiScore").textContent = `${{fmtScore(best.score, best.source)}} Elo`;
        document.getElementById("kpiScoreSub").textContent = `${{best.model}} (${{best.effort}}) • ${{best.source}}`;
        document.getElementById("kpiPareto").textContent = `${{efficient.length}} of ${{rows.length}}`;
        document.getElementById("kpiCountSub").textContent = `${{efficient.filter(r => r.source === "Observed").length}} measured scores on the frontier`;

        const provMap = {{}};
        rows.forEach(r => {{
          if (!provMap[r.pgrp]) provMap[r.pgrp] = [];
          provMap[r.pgrp].push(r.sae);
        }});
        const provBest = Object.entries(provMap)
          .map(([p, arr]) => [p, arr.reduce((a, b) => a + b, 0) / arr.length])
          .sort((a, b) => b[1] - a[1])[0];
        document.getElementById("kpiProv").textContent = provBest[0];
        document.getElementById("kpiProvSub").textContent = `Mean ${{provBest[1] >= 0 ? "+" : ""}}${{provBest[1].toFixed(1)}} Elo vs. frontier`;
      }}

      renderPlot(rows, paretoRows, gridX, gridY, isSub);
      renderTable();
    }}

    function fmtCost(c, sub = currentMode.startsWith("sub")) {{
      if (sub || c < 0.1) return "$" + c.toFixed(4);
      return "$" + c.toFixed(2);
    }}

    function fmtScore(s, src) {{
      return src === "Observed" ? String(Math.round(s)) : s.toFixed(1);
    }}

    function renderPlot(rows, paretoRows, gridX, gridY, isSub) {{
      const traces = [
        {{
          x: gridX,
          y: gridY,
          mode: "lines",
          line: {{ color: "#1E293B", width: 2.5 }},
          name: "Fitted frontier",
          hoverinfo: "skip",
        }},
        {{
          x: paretoRows.map(r => r.eff_cost),
          y: paretoRows.map(r => r.score),
          mode: "lines",
          line: {{ color: "#0F766E", width: 1.6, dash: "dash" }},
          name: `Pareto frontier (${{paretoRows.length}})`,
          hoverinfo: "skip",
        }},
      ];

      for (const pgrp of ["Anthropic", "Google", "OpenAI", "Other"]) {{
        for (const isObs of [true, false]) {{
          const sub = rows.filter(r => r.pgrp === pgrp && (r.source === "Observed") === isObs);
          if (!sub.length) continue;
          const trace = {{
            x: sub.map(r => r.eff_cost),
            y: sub.map(r => r.score),
            mode: "markers",
            type: "scatter",
            name: `${{pgrp}} (${{isObs ? "Obs" : "Est"}})`,
            marker: {{
              size: isObs ? 10 : 8.5,
              color: isObs ? COLORS[pgrp] : "rgba(255,255,255,0.85)",
              line: {{ color: isObs ? "#ffffff" : COLORS[pgrp], width: isObs ? 1.2 : 2 }},
            }},
            text: sub.map(r =>
              `<b>${{r.model}} (${{r.effort}})</b><br>` +
              `Score ${{r.source.toLowerCase()}} • API cost ${{r.cost_source.toLowerCase()}}<br>` +
              `Arena Score: <b>${{fmtScore(r.score, r.source)}}</b> (Expected: ${{r.expected.toFixed(1)}})<br>` +
              `Elo vs. Frontier: <b>${{r.sae >= 0 ? "+" : ""}}${{r.sae.toFixed(1)}}</b>` +
              ` • Rank #${{r.rank}}<br>` +
              `Effective Cost: <b>${{fmtCost(r.eff_cost)}}</b>` +
              (isSub ? ` (API ${{fmtCost(r.api_cost, false)}} / ${{r.mult.toFixed(1)}}x)` : "") +
              (r.pareto ? "<br><b>★ Pareto efficient</b>" : "")
            ),
            hoverinfo: "text",
          }};
          traces.push(trace);
        }}
      }}

      const xTitle = isSub
        ? "Subscription cost per task (USD, log scale)"
        : "API cost per task (USD, log scale)";

      Plotly.newPlot("chart", traces, {{
        xaxis: {{ type: "log", title: xTitle, gridcolor: "#e2e8f0", tickprefix: "$" }},
        yaxis: {{ title: "Arena Score (Elo)", gridcolor: "#e2e8f0", range: [{y_min}, {y_max}] }},
        margin: {{ l: 64, r: 24, t: 20, b: 56 }},
        legend: {{ orientation: "h", y: -0.18, x: 0, font: {{ size: 11 }} }},
        hovermode: "closest",
        paper_bgcolor: "#ffffff",
        plot_bgcolor: "#ffffff",
      }}, {{ responsive: true, displaylogo: false }});
    }}

    function effortRank(val) {{
      const key = String(val || "").toLowerCase();
      return Object.prototype.hasOwnProperty.call(EFFORT_ORDER, key) ? EFFORT_ORDER[key] : 99;
    }}

    function sourceRank(val) {{
      return Object.prototype.hasOwnProperty.call(SOURCE_ORDER, val) ? SOURCE_ORDER[val] : -1;
    }}

    function compareRows(a, b) {{
      const dir = sortDir === "asc" ? 1 : -1;
      let cmp = 0;

      switch (sortKey) {{
        case "rank":
          cmp = a.rank - b.rank;
          break;
        case "model":
          cmp = a.model.localeCompare(b.model, undefined, {{ numeric: true, sensitivity: "base" }});
          if (cmp !== 0) return cmp * dir;
          cmp = effortRank(a.effort) - effortRank(b.effort);
          if (cmp !== 0) return cmp;
          return a.rank - b.rank;
        case "provider":
          cmp = a.provider.localeCompare(b.provider, undefined, {{ sensitivity: "base" }});
          break;
        case "effort":
          cmp = effortRank(a.effort) - effortRank(b.effort);
          if (cmp === 0) cmp = a.effort.localeCompare(b.effort, undefined, {{ sensitivity: "base" }});
          break;
        case "eff_cost":
          cmp = a.eff_cost - b.eff_cost;
          break;
        case "score":
          cmp = a.score - b.score;
          break;
        case "expected":
          cmp = a.expected - b.expected;
          break;
        case "sae":
          cmp = a.sae - b.sae;
          break;
        case "source":
          cmp = sourceRank(a.source) - sourceRank(b.source);
          if (cmp === 0) cmp = a.source.localeCompare(b.source, undefined, {{ sensitivity: "base" }});
          break;
        case "cost_source":
          cmp = sourceRank(a.cost_source) - sourceRank(b.cost_source);
          break;
        case "pareto":
          cmp = Number(a.pareto) - Number(b.pareto);
          break;
      }}

      if (cmp !== 0) return cmp * dir;
      return a.rank - b.rank;
    }}

    function updateSortHeaders() {{
      document.getElementById("phoneSort").value = sortKey;
      document.getElementById("reverseSort").textContent = sortDir === "asc" ? "↑" : "↓";
      document.querySelectorAll("th.sortable").forEach(th => {{
        const key = th.dataset.sort;
        const isActive = key === sortKey;
        th.classList.toggle("sort-active", isActive);
        th.classList.toggle("sort-asc", isActive && sortDir === "asc");
        th.classList.toggle("sort-desc", isActive && sortDir === "desc");
        th.setAttribute("aria-sort", isActive ? (sortDir === "asc" ? "ascending" : "descending") : "none");
      }});
    }}

    function toggleSort(key) {{
      if (sortKey === key) {{
        sortDir = sortDir === "asc" ? "desc" : "asc";
      }} else {{
        sortKey = key;
        sortDir = DEFAULT_SORT_DIR[key] || "asc";
      }}
      renderTable();
    }}

    function fmtSigned(v) {{
      return (v >= 0 ? "+" : "") + v.toFixed(1);
    }}

    function renderTable() {{
      updateSortHeaders();
      const q = document.getElementById("searchBox").value.trim().toLowerCase();
      const onlyPareto = document.getElementById("paretoOnly").checked;
      const words = q.split(/\\s+/);
      const filtered = currentRows.filter(r => {{
        const text = [r.model, r.provider, r.effort].join(" ").toLowerCase();
        return (!onlyPareto || r.pareto) && words.every(w => text.includes(w));
      }});

      const sorted = [...filtered].sort(compareRows);
      const meta = document.getElementById("tableMeta");
      meta.textContent = `Showing ${{sorted.length}} of ${{currentRows.length}} settings`;

      if (!sorted.length) {{
        document.getElementById("tableBody").innerHTML =
          '<tr><td colspan="11" style="text-align:center;color:var(--muted);padding:1.25rem;">No matching configurations</td></tr>';
        return;
      }}

      document.getElementById("tableBody").innerHTML = sorted.map(r => {{
        const parCell = r.pareto ? '<span class="badge b-par">Yes</span>' : '<span class="muted">No</span>';
        return `
          <tr>
            <td class="num">${{r.rank}}</td>
            <td><b>${{r.model}}</b></td>
            <td>${{r.effort}}</td>
            <td class="num">${{fmtCost(r.eff_cost)}}</td>
            <td class="num ${{r.sae >= 0 ? "pos" : "neg"}}">${{fmtSigned(r.sae)}}</td>
            <td>${{parCell}}</td>
            <td class="num">${{fmtScore(r.score, r.source)}}</td>
            <td class="num">${{r.expected.toFixed(1)}}</td>
            <td><span class="badge ${{r.source === "Observed" ? "b-obs" : "b-est"}}">${{r.source}}</span></td>
            <td>${{r.cost_source}}</td>
            <td>${{r.provider}}</td>
          </tr>
        `;
      }}).join("");
    }}

    // Wire events
    document.querySelectorAll(".mode-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".mode-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        currentMode = btn.dataset.mode;
        document.getElementById("subControls").classList.toggle("hidden", !currentMode.startsWith("sub"));
        if (TIER_PRESETS[currentMode]) setSliders(TIER_PRESETS[currentMode]);
        recompute();
      }});
    }});

    SLIDER_KEYS.forEach(k => {{
      document.getElementById("sl_" + k).addEventListener("input", e => {{
        document.getElementById("val_" + k).textContent = parseFloat(e.target.value).toFixed(1) + "x";
        recompute();
      }});
    }});

    document.getElementById("obsOnly").addEventListener("change", recompute);
    document.getElementById("paretoOnly").addEventListener("change", renderTable);
    document.querySelectorAll(".prov-chk").forEach(chk => chk.addEventListener("change", recompute));
    document.getElementById("searchBox").addEventListener("input", renderTable);
    const phoneSort = document.getElementById("phoneSort");
    phoneSort.addEventListener("change", () => toggleSort(phoneSort.value));
    document.getElementById("reverseSort").addEventListener("click", () => toggleSort(sortKey));
    document.querySelectorAll("th.sortable").forEach(th => {{
      phoneSort.add(new Option(th.textContent.trim(), th.dataset.sort));
      th.addEventListener("click", () => toggleSort(th.dataset.sort));
      th.addEventListener("keydown", e => {{
        if (e.key === "Enter" || e.key === " ") {{
          e.preventDefault();
          toggleSort(th.dataset.sort);
        }}
      }});
    }});

    document.getElementById("resetBtn").addEventListener("click", () => {{
      document.getElementById("obsOnly").checked = false;
      document.getElementById("paretoOnly").checked = false;
      document.querySelectorAll(".prov-chk").forEach(chk => chk.checked = true);
      document.getElementById("searchBox").value = "";
      sortKey = "rank";
      sortDir = "asc";
      if (TIER_PRESETS[currentMode]) {{
        setSliders(TIER_PRESETS[currentMode]);
      }} else {{
        setSliders(TIER_PRESETS.sub100);
      }}
      recompute();
    }});

    recompute();
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_HTML.relative_to(ROOT)} ({len(records)} settings)")


if __name__ == "__main__":
    main()
