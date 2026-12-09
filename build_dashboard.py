"""
Build self-contained interactive Plotly dashboard at docs/index.html for GitHub Pages.

Reads outputs/arena_score_vs_cost_ranking.xlsx and data/subscription_subsidies.xlsx
and embeds the dataset directly into docs/index.html so it runs client-side with zero
backend dependencies.
"""

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
API_XLSX = ROOT / "outputs" / "arena_score_vs_cost_ranking.xlsx"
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
    if model.startswith("GPT-6 Astra") or model.startswith("GPT-6.2 Astra"):
        return "openai_astra"
    if provider == "OpenAI":
        return "openai_std"
    if provider == "Muse":
        return "muse"
    return "other"


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    df = pd.read_excel(API_XLSX, sheet_name="Ranking")

    records = []
    for _, r in df.iterrows():
        prov = str(r["Provider"])
        model = str(r["Model"])
        records.append(
            {
                "model": model,
                "provider": prov,
                "pgrp": prov if prov in ("Anthropic", "Google", "OpenAI", "Muse") else "Other",
                "family": classify_family(model, prov),
                "effort": str(r["Effort"]),
                "api_cost": round(float(r["Arena Cost"]), 4),
                "score": float(r["Arena Score"]),
                "se": round(float(r["Score_SE"]), 1),
                "source": str(r["Source"]),
                "cache_disc": 0.95 if prov in ("Anthropic", "Google", "OpenAI") else 0.90,
            }
        )

    data_json = json.dumps(records)
    n_total = len(records)
    n_obs = sum(1 for r in records if r["source"] == "Observed")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Tokenomics — Interactive LLM Value Explorer</title>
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
      max-width: 1360px;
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
    main {{ max-width: 1360px; margin: 1.25rem auto 3rem; padding: 0 1.25rem; }}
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
    .kpi .k-val {{ font-size: 1.25rem; font-weight: 700; margin-top: 0.2rem; color: var(--text); }}
    .kpi .k-sub {{ font-size: 0.8rem; color: var(--muted); margin-top: 0.1rem; }}
    #chart {{ width: 100%; height: 570px; }}
    .table-head {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      margin-bottom: 0.75rem;
    }}
    .table-sub {{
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
    .table-wrap {{ overflow-x: auto; max-height: 520px; overflow-y: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
    th, td {{ padding: 0.5rem 0.65rem; text-align: left; border-bottom: 1px solid #f1f5f9; white-space: nowrap; }}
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
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <div>
        <h1>Tokenomics: Interactive LLM Value Explorer</h1>
        <p>Arena Score vs. Cost across {n_total} model/effort configurations — live Pareto frontier, prompt caching, and per-model subscription subsidies</p>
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
          <button class="mode-btn" data-mode="cached">API + Prompt Caching</button>
          <button class="mode-btn" data-mode="sub20">Sub: $20/mo</button>
          <button class="mode-btn" data-mode="sub100">Sub: $100/mo</button>
          <button class="mode-btn" data-mode="sub200">Sub: $200/mo</button>
        </div>
        <div class="toggles">
          <label><input type="checkbox" id="obsOnly" /> Observed Only (n={n_obs})</label>
          <label><input type="checkbox" id="showSE" /> Show ±1 SE Error Bars</label>
          <label><input type="checkbox" class="prov-chk" value="Anthropic" checked /> Anthropic</label>
          <label><input type="checkbox" class="prov-chk" value="Google" checked /> Google</label>
          <label><input type="checkbox" class="prov-chk" value="OpenAI" checked /> OpenAI</label>
          <label><input type="checkbox" class="prov-chk" value="Muse" checked /> Muse</label>
          <label><input type="checkbox" class="prov-chk" value="Other" checked /> Other</label>
          <button class="reset-btn" id="resetBtn" type="button">Reset to Defaults</button>
        </div>
      </div>

      <div id="cacheControl" class="sliders-grid hidden">
        <div class="slider-item">
          <label>Prompt Cache Hit Rate <span id="valCacheHit">90%</span></label>
          <input type="range" id="cacheHit" min="0" max="95" step="5" value="90" />
        </div>
      </div>

      <div id="subControls" class="sliders-grid hidden">
        <div class="slider-item">
          <label>Claude Opus 5.5 <span id="val_claude_opus">57.3x</span></label>
          <input type="range" id="sl_claude_opus" min="1" max="80" step="0.1" value="57.3" />
        </div>
        <div class="slider-item">
          <label>Claude Fable 5.2 <span id="val_claude_fable">12.3x</span></label>
          <input type="range" id="sl_claude_fable" min="1" max="80" step="0.1" value="12.3" />
        </div>
        <div class="slider-item">
          <label>Claude Sonnet 5.5 <span id="val_claude_sonnet">42.1x</span></label>
          <input type="range" id="sl_claude_sonnet" min="1" max="80" step="0.1" value="42.1" />
        </div>
        <div class="slider-item">
          <label>Claude Haiku 5.5 <span id="val_claude_haiku">38.4x</span></label>
          <input type="range" id="sl_claude_haiku" min="1" max="80" step="0.1" value="38.4" />
        </div>
        <div class="slider-item">
          <label>Gemini Neon / Hydrogen <span id="val_gemini_std">26.1x</span></label>
          <input type="range" id="sl_gemini_std" min="1" max="80" step="0.1" value="26.1" />
        </div>
        <div class="slider-item">
          <label>Gemini 4 Carbon <span id="val_gemini_carbon">8.7x</span></label>
          <input type="range" id="sl_gemini_carbon" min="1" max="80" step="0.1" value="8.7" />
        </div>
        <div class="slider-item">
          <label>ChatGPT Sol / Terra / Luna <span id="val_openai_std">21.8x</span></label>
          <input type="range" id="sl_openai_std" min="1" max="80" step="0.1" value="21.8" />
        </div>
        <div class="slider-item">
          <label>ChatGPT Astra (6 / 6.2) <span id="val_openai_astra">17.6x</span></label>
          <input type="range" id="sl_openai_astra" min="1" max="80" step="0.1" value="17.6" />
        </div>
        <div class="slider-item">
          <label>Muse Code (Meta) <span id="val_muse">10.1x</span></label>
          <input type="range" id="sl_muse" min="1" max="80" step="0.1" value="10.1" />
        </div>
      </div>
    </section>

    <section class="kpis">
      <div class="kpi">
        <div class="k-label">#1 Relative to Frontier</div>
        <div class="k-val" id="kpiTopModel">—</div>
        <div class="k-sub" id="kpiTopSub">—</div>
      </div>
      <div class="kpi">
        <div class="k-label">Frontier Curve Fit</div>
        <div class="k-val" id="kpiFit">—</div>
        <div class="k-sub" id="kpiFitSub">—</div>
      </div>
      <div class="kpi">
        <div class="k-label">Pareto Frontier Configs</div>
        <div class="k-val" id="kpiPareto">—</div>
        <div class="k-sub" id="kpiCountSub">—</div>
      </div>
      <div class="kpi">
        <div class="k-label">Closest Provider (Mean vs. Frontier)</div>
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
          <h3 style="margin:0;font-size:1.05rem;">Live Ranking Relative to Pareto Frontier</h3>
          <div class="table-sub" id="tableMeta">Click any column header to sort</div>
        </div>
        <input type="text" id="searchBox" placeholder="Filter by model, provider, or effort..." />
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th class="num sortable" data-sort="rank" tabindex="0" aria-sort="ascending">Rank<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="model" tabindex="0" aria-sort="none">Model<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="provider" tabindex="0" aria-sort="none">Provider<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="effort" tabindex="0" aria-sort="none">Effort<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="eff_cost" tabindex="0" aria-sort="none">Effective Cost<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="score" tabindex="0" aria-sort="none">Arena Score<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="expected" tabindex="0" aria-sort="none">Frontier Expected<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="sae" tabindex="0" aria-sort="none">Elo vs. Frontier<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="source" tabindex="0" aria-sort="none">Source<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="pareto" tabindex="0" aria-sort="none">Pareto<span class="sort-ind" aria-hidden="true"></span></th>
            </tr>
          </thead>
          <tbody id="tableBody"></tbody>
        </table>
      </div>
    </section>
  </main>

  <script>
    const RAW_DATA = {data_json};
    const COLORS = {{ Anthropic: "#D95F02", Google: "#1B78D0", OpenAI: "#1B9E77", Muse: "#7570B3", Other: "#64748B" }};
    const TIER_PRESETS = {{
      sub20:  {{ claude_opus: 58.9, claude_fable: 1.0,  claude_sonnet: 41.9, claude_haiku: 46.7, gemini_std: 26.1, gemini_carbon: 8.7,  openai_std: 9.3,  openai_astra: 1.0,  muse: 8.1  }},
      sub100: {{ claude_opus: 57.3, claude_fable: 12.3, claude_sonnet: 42.1, claude_haiku: 38.4, gemini_std: 26.1, gemini_carbon: 8.7,  openai_std: 21.8, openai_astra: 17.6, muse: 10.1 }},
      sub200: {{ claude_opus: 58.6, claude_fable: 12.3, claude_sonnet: 42.7, claude_haiku: 38.4, gemini_std: 52.2, gemini_carbon: 17.4, openai_std: 22.4, openai_astra: 17.7, muse: 10.1 }},
    }};
    const SLIDER_KEYS = ["claude_opus", "claude_fable", "claude_sonnet", "claude_haiku", "gemini_std", "gemini_carbon", "openai_std", "openai_astra", "muse"];
    const INPUT_SHARE = 0.85 / (0.85 + 5.0 * 0.15);
    const OUTPUT_SHARE = 1.0 - INPUT_SHARE;

    const EFFORT_ORDER = {{
      "none given": 0,
      "non-reasoning": 1,
      "low": 2,
      "medium": 3,
      "high": 4,
      "xhigh": 5,
      "max": 6,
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

    function minimize1D(fn, lo, hi, steps = 200) {{
      let bestX = lo, bestVal = Infinity;
      for (let i = 0; i <= steps; i++) {{
        const x = lo + (i / steps) * (hi - lo);
        const v = fn(x);
        if (v < bestVal) {{ bestVal = v; bestX = x; }}
      }}
      // Golden-section refinement around grid optimum
      const h = (hi - lo) / steps;
      let a = Math.max(lo, bestX - h), b = Math.min(hi, bestX + h);
      const phi = (Math.sqrt(5) - 1) / 2;
      let c = b - phi * (b - a), d = a + phi * (b - a);
      let fc = fn(c), fd = fn(d);
      for (let iter = 0; iter < 30; iter++) {{
        if (fc < fd) {{
          b = d; d = c; fd = fc; c = b - phi * (b - a); fc = fn(c);
        }} else {{
          a = c; c = d; fc = fd; d = a + phi * (b - a); fd = fn(d);
        }}
      }}
      return (a + b) / 2;
    }}

    function fitBestFrontier(paretoRows) {{
      // Select minimum-AICc model among strictly increasing, strictly concave families:
      // Semi-Log (k=2), Generalized Box-Cox Power Law (k=3, p in [-0.5, 0.5]), Shifted Log (k=3)
      const xs = paretoRows.map(r => r.eff_cost);
      const lxs = xs.map(x => Math.log(x));
      const ys = paretoRows.map(r => r.score);
      const n = ys.length;
      const yMean = ys.reduce((a, b) => a + b, 0) / n;
      const tss = ys.reduce((s, y) => s + (y - yMean) ** 2, 0) || 1;

      // 1. Semi-Log (k_reg = 2)
      const slOls = olsFromFeature(lxs, ys);
      const semiCand = {{
        kind: "semilog",
        name: "Semi-Log",
        r2: 1 - slOls.rss / tss,
        rmse: Math.sqrt(slOls.rss / n),
        aicc: aiccGauss(slOls.rss, n, 2),
        label: `${{slOls.a.toFixed(1)}} + ${{slOls.b.toFixed(1)}}·ln(C)`,
        predict: c => slOls.a + slOls.b * Math.log(c),
      }};
      if (n <= 5) return semiCand;

      // 2. Generalized Box-Cox Power Law: a + b*(C^p - 1)/p, p in [-0.5, 0.5]
      const bcFeat = (c, p) => Math.abs(p) < 1e-5 ? Math.log(c) : (Math.pow(c, p) - 1) / p;
      const pOpt = minimize1D(p => olsFromFeature(xs.map(x => bcFeat(x, p)), ys).rss, -0.5, 0.5, 200);
      const bcOls = olsFromFeature(xs.map(x => bcFeat(x, pOpt)), ys);
      let bcName = "Box-Cox Power", bcLabel = `${{bcOls.a.toFixed(1)}} + ${{bcOls.b.toFixed(1)}}·(C^${{pOpt.toFixed(3)}}-1)/${{pOpt.toFixed(3)}}`;
      if (pOpt > 0.005) {{
        const a0 = bcOls.a - bcOls.b / pOpt, b0 = bcOls.b / pOpt;
        bcName = "Power Law";
        bcLabel = `${{a0.toFixed(1)}} + ${{b0.toFixed(1)}}·C^${{pOpt.toFixed(3)}}`;
      }} else if (pOpt < -0.005) {{
        const sMax = bcOls.a - bcOls.b / pOpt, b0 = -bcOls.b / pOpt;
        bcName = "Saturating Power";
        bcLabel = `${{sMax.toFixed(1)}} - ${{b0.toFixed(1)}}·C^${{pOpt.toFixed(3)}}`;
      }}
      const bcCand = {{
        kind: pOpt < -0.005 ? "saturating_power" : "power",
        name: bcName,
        r2: 1 - bcOls.rss / tss,
        rmse: Math.sqrt(bcOls.rss / n),
        aicc: aiccGauss(bcOls.rss, n, 3),
        label: bcLabel,
        predict: c => bcOls.a + bcOls.b * bcFeat(c, pOpt),
      }};

      // 3. Shifted Log: a + b*ln(C + s), s > 0
      const minX = Math.min(...xs), maxX = Math.max(...xs);
      const logLo = Math.log(minX * 1e-4), logHi = Math.log(maxX * 2.0);
      const lsOpt = minimize1D(ls => {{
        const s = Math.exp(ls);
        return olsFromFeature(xs.map(x => Math.log(x + s)), ys).rss;
      }}, logLo, logHi, 200);
      const sOpt = Math.exp(lsOpt);
      const shOls = olsFromFeature(xs.map(x => Math.log(x + sOpt)), ys);
      const sFmt = sOpt < 0.01 ? sOpt.toFixed(4) : sOpt.toFixed(3);
      const shCand = {{
        kind: "shifted_log",
        name: "Shifted Log",
        r2: 1 - shOls.rss / tss,
        rmse: Math.sqrt(shOls.rss / n),
        aicc: aiccGauss(shOls.rss, n, 3),
        label: `${{shOls.a.toFixed(1)}} + ${{shOls.b.toFixed(1)}}·ln(C + ${{sFmt}})`,
        predict: c => shOls.a + shOls.b * Math.log(c + sOpt),
      }};

      const cands = [semiCand, bcCand, shCand];
      cands.sort((a, b) => a.aicc - b.aicc);
      return cands[0];
    }}

    function recompute() {{
      const obsOnly = document.getElementById("obsOnly").checked;
      const showSE = document.getElementById("showSE").checked;
      const activeProvs = new Set(
        Array.from(document.querySelectorAll(".prov-chk:checked")).map(c => c.value)
      );
      const isSub = currentMode.startsWith("sub");
      const hitRate = parseFloat(document.getElementById("cacheHit").value) / 100.0;
      const subs = getSliderSubs();

      let rows = RAW_DATA.filter(r => {{
        if (obsOnly && r.source !== "Observed") return false;
        if (!activeProvs.has(r.pgrp)) return false;
        if (isSub && r.pgrp === "Other") return false;
        return true;
      }}).map(r => {{
        let eff_cost = r.api_cost;
        let mult = 1.0;
        if (currentMode === "cached") {{
          eff_cost = r.api_cost * (OUTPUT_SHARE + INPUT_SHARE * ((1 - hitRate) + hitRate * (1 - r.cache_disc)));
        }} else if (isSub) {{
          mult = subs[r.family] || 1.0;
          eff_cost = r.api_cost / mult;
        }}
        return {{ ...r, eff_cost, mult }};
      }});

      // Compute Pareto frontier
      const sortedCost = [...rows].sort((a, b) => a.eff_cost - b.eff_cost || b.score - a.score);
      let bestScore = -Infinity;
      const paretoSet = new Set();
      for (const r of sortedCost) {{
        if (r.score > bestScore) {{
          paretoSet.add(r.model + "|" + r.effort);
          bestScore = r.score;
        }}
      }}
      rows.forEach(r => r.pareto = paretoSet.has(r.model + "|" + r.effort));

      const paretoRows = rows.filter(r => r.pareto).sort((a, b) => a.eff_cost - b.eff_cost);
      const fit = fitBestFrontier(paretoRows.length >= 3 ? paretoRows : rows);

      rows.forEach(r => {{
        r.expected = fit.predict(r.eff_cost);
        r.sae = r.score - r.expected;
      }});
      rows.sort((a, b) => b.sae - a.sae);
      rows.forEach((r, idx) => r.rank = idx + 1);
      currentRows = rows;

      // KPIs
      if (rows.length > 0) {{
        const top = rows[0];
        document.getElementById("kpiTopModel").textContent = `${{top.model}} (${{top.effort}})`;
        document.getElementById("kpiTopSub").textContent = `${{top.sae >= 0 ? "+" : ""}}${{top.sae.toFixed(1)}} Elo vs. frontier • Score ${{top.score}}`;
        document.getElementById("kpiFit").textContent = `${{fit.name}} (R² = ${{fit.r2.toFixed(4)}})`;
        document.getElementById("kpiFitSub").textContent = `${{fit.label}} • RMSE ±${{fit.rmse.toFixed(1)}} Elo`;
        document.getElementById("kpiPareto").textContent = `${{paretoRows.length}} configs`;
        document.getElementById("kpiCountSub").textContent = `out of ${{rows.length}} displayed`;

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

      renderPlot(rows, paretoRows, fit, showSE, isSub);
      renderTable();
    }}

    function fmtCost(c) {{
      if (c < 0.01) return "$" + c.toFixed(4);
      if (c < 0.1) return "$" + c.toFixed(3);
      return "$" + c.toFixed(2);
    }}

    function renderPlot(rows, paretoRows, fit, showSE, isSub) {{
      const minC = Math.min(...rows.map(r => r.eff_cost)) * 0.8;
      const maxC = Math.max(...rows.map(r => r.eff_cost)) * 1.25;
      const gridX = [], gridY = [], gridUp = [], gridDn = [];
      for (let i = 0; i <= 120; i++) {{
        const c = Math.exp(Math.log(minC) + (i / 120) * (Math.log(maxC) - Math.log(minC)));
        const y = fit.predict(c);
        gridX.push(c);
        gridY.push(y);
        gridUp.push(y + fit.rmse);
        gridDn.push(y - fit.rmse);
      }}

      const traces = [
        {{
          x: [...gridX, ...[...gridX].reverse()],
          y: [...gridUp, ...[...gridDn].reverse()],
          fill: "toself",
          fillcolor: "rgba(203, 213, 225, 0.35)",
          line: {{ color: "transparent" }},
          name: `±1 Frontier RMSE (±${{fit.rmse.toFixed(0)}} Elo)`,
          hoverinfo: "skip",
          type: "scatter",
        }},
        {{
          x: gridX,
          y: gridY,
          mode: "lines",
          line: {{ color: "#1E293B", width: 2.5 }},
          name: `Frontier Curve (${{fit.name}})`,
          hoverinfo: "skip",
        }},
        {{
          x: paretoRows.map(r => r.eff_cost),
          y: paretoRows.map(r => r.score),
          mode: "lines",
          line: {{ color: "#0F766E", width: 1.6, dash: "dash" }},
          name: `Pareto Frontier (${{paretoRows.length}})`,
          hoverinfo: "skip",
        }},
      ];

      for (const pgrp of ["Anthropic", "Google", "OpenAI", "Muse", "Other"]) {{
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
              `Provider: ${{r.provider}} | ${{r.source}}${{r.se > 0 ? ` (±${{r.se}} Elo SE)` : ""}}<br>` +
              `Arena Score: <b>${{r.score}}</b> (Expected: ${{r.expected.toFixed(1)}})<br>` +
              `Elo vs. Frontier: <b>${{r.sae >= 0 ? "+" : ""}}${{r.sae.toFixed(1)}}</b> (Rank #${{r.rank}})<br>` +
              `Effective Cost: <b>${{fmtCost(r.eff_cost)}}</b>` +
              (isSub ? ` (API ${{fmtCost(r.api_cost)}} / ${{r.mult.toFixed(1)}}x)` : "") +
              (r.pareto ? "<br><b>★ Pareto Frontier</b>" : "")
            ),
            hoverinfo: "text",
          }};
          if (showSE && !isObs) {{
            trace.error_y = {{
              type: "data",
              array: sub.map(r => r.se),
              visible: true,
              color: COLORS[pgrp],
              thickness: 1.1,
              width: 3,
              opacity: 0.55,
            }};
          }}
          traces.push(trace);
        }}
      }}

      const xTitle = isSub
        ? "Effective Subscription Cost per Arena Benchmark (USD, log scale)"
        : (currentMode === "cached"
            ? "Prompt-Cached Coding-Agent Cost per Arena Benchmark (USD, log scale)"
            : "API Arena Cost (USD, log scale)");

      Plotly.newPlot("chart", traces, {{
        xaxis: {{ type: "log", title: xTitle, gridcolor: "#e2e8f0", tickprefix: "$" }},
        yaxis: {{ title: "Arena Score (Elo)", gridcolor: "#e2e8f0", range: [985, 1465] }},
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
        case "pareto":
          cmp = (a.pareto ? 1 : 0) - (b.pareto ? 1 : 0);
          break;
      }}

      if (cmp !== 0) return cmp * dir;
      return a.rank - b.rank;
    }}

    function updateSortHeaders() {{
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

    function renderTable() {{
      updateSortHeaders();
      const q = document.getElementById("searchBox").value.trim().toLowerCase();
      const filtered = q
        ? currentRows.filter(r =>
            r.model.toLowerCase().includes(q) ||
            r.provider.toLowerCase().includes(q) ||
            r.effort.toLowerCase().includes(q)
          )
        : currentRows;

      const sorted = [...filtered].sort(compareRows);
      const meta = document.getElementById("tableMeta");
      if (meta) {{
        meta.textContent = q
          ? `Showing ${{sorted.length}} of ${{currentRows.length}} configs • Click any column header to sort`
          : `${{currentRows.length}} configs • Click any column header to sort`;
      }}

      if (!sorted.length) {{
        document.getElementById("tableBody").innerHTML =
          '<tr><td colspan="10" style="text-align:center;color:var(--muted);padding:1.25rem;">No matching configurations</td></tr>';
        return;
      }}

      document.getElementById("tableBody").innerHTML = sorted.map(r => `
        <tr>
          <td class="num">${{r.rank}}</td>
          <td><b>${{r.model}}</b></td>
          <td>${{r.provider}}</td>
          <td>${{r.effort}}</td>
          <td class="num">${{fmtCost(r.eff_cost)}}</td>
          <td class="num">${{r.score}}</td>
          <td class="num">${{r.expected.toFixed(1)}}</td>
          <td class="num ${{r.sae >= 0 ? "pos" : "neg"}}">${{r.sae >= 0 ? "+" : ""}}${{r.sae.toFixed(1)}}</td>
          <td><span class="badge ${{r.source === "Observed" ? "b-obs" : "b-est"}}">${{r.source}}</span></td>
          <td>${{r.pareto ? '<span class="badge b-par">Pareto</span>' : ""}}</td>
        </tr>
      `).join("");
    }}

    // Wire events
    document.querySelectorAll(".mode-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".mode-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        currentMode = btn.dataset.mode;
        document.getElementById("cacheControl").classList.toggle("hidden", currentMode !== "cached");
        document.getElementById("subControls").classList.toggle("hidden", !currentMode.startsWith("sub"));
        if (TIER_PRESETS[currentMode]) setSliders(TIER_PRESETS[currentMode]);
        recompute();
      }});
    }});

    document.getElementById("cacheHit").addEventListener("input", e => {{
      document.getElementById("valCacheHit").textContent = e.target.value + "%";
      recompute();
    }});

    SLIDER_KEYS.forEach(k => {{
      document.getElementById("sl_" + k).addEventListener("input", e => {{
        document.getElementById("val_" + k).textContent = parseFloat(e.target.value).toFixed(1) + "x";
        recompute();
      }});
    }});

    document.getElementById("obsOnly").addEventListener("change", recompute);
    document.getElementById("showSE").addEventListener("change", recompute);
    document.querySelectorAll(".prov-chk").forEach(chk => chk.addEventListener("change", recompute));
    document.getElementById("searchBox").addEventListener("input", renderTable);
    document.querySelectorAll("th.sortable").forEach(th => {{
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
      document.getElementById("showSE").checked = false;
      document.querySelectorAll(".prov-chk").forEach(chk => chk.checked = true);
      document.getElementById("searchBox").value = "";
      document.getElementById("cacheHit").value = 90;
      document.getElementById("valCacheHit").textContent = "90%";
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
    print(f"Wrote {OUT_HTML.relative_to(ROOT)} ({len(records)} configs embedded)")


if __name__ == "__main__":
    main()
