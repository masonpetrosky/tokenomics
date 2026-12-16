"""Embed paired simulation summaries in the interactive value dashboard."""

import json
from pathlib import Path
import numpy as np
import pandas as pd

from analyze import (
    MI_DRAWS,
    MIN_WIN_RATE,
    SUPERSEDED_MODELS,
    compute_cohort_mask,
    compute_elo_cutoff,
    evaluate_mi_frontier,
    fit_imputation_model,
    generate_mi_draws,
    load_merged_dataset,
)
from quality import order_quality
from analyze_subscriptions import SUBSIDY_PATH, match_subsidy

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


def build_mi_preset_payload(
    df: pd.DataFrame,
    score_draws: np.ndarray,
    cost_draws: np.ndarray,
    row_indices: np.ndarray,
    cost_divisors: np.ndarray,
    x_grid: np.ndarray,
) -> dict:
    mi = evaluate_mi_frontier(
        score_draws=score_draws,
        cost_draws=cost_draws,
        x_grid=x_grid,
        row_indices=row_indices,
        cost_divisors=cost_divisors,
    )
    rows_map = {}
    for local_i, global_i in enumerate(row_indices):
        key = f"{df['Model'].iloc[global_i]}|{df['Effort'].iloc[global_i]}"
        rows_map[key] = {
            "quality": float(mi.mean_quality[local_i]),
            "expected": float(mi.mi_expected[local_i]),
            "sae": float(mi.mi_sae[local_i]),
            "sd": float(mi.sae_sd[local_i]),
            "ci_lo": float(mi.ci_lo[local_i]),
            "ci_hi": float(mi.ci_hi[local_i]),
            "p_pareto": float(mi.p_pareto[local_i]),
            "tie": float(mi.p_cheaper_tie[local_i]),
        }
    return {
        "n_draws": mi.n_draws,
        "mean_weights": [round(float(w), 4) for w in mi.mean_weights],
        "mean_n_pareto": round(float(mi.mean_n_pareto), 1),
        "mean_rmse": round(float(mi.mean_frontier_rmse), 1),
        "grid_x": [round(float(v), 6) for v in mi.x_grid],
        "curve_mean": [round(float(v), 2) for v in mi.curve_mean],
        "curve_sd": [round(float(v), 2) for v in mi.curve_sd],
        "rows": rows_map,
    }


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    df_raw = load_merged_dataset()
    df_all, imp_model = fit_imputation_model(df_raw, verbose=False)
    raw_draws, cost_draws = generate_mi_draws(imp_model, ordered=False)
    ordered_draws = order_quality(raw_draws, imp_model.quality)
    sub_rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")

    # Restrict dashboard cohort to active (non-superseded) models with >= 20% win rate vs. #1
    active_scores = df_all.loc[~df_all["Model"].isin(SUPERSEDED_MODELS), "Arena Score"].values
    top_score = float(active_scores.max())
    elo_cutoff = compute_elo_cutoff(active_scores)
    y_min = int(np.floor(elo_cutoff)) - 12
    y_max = int(np.ceil(top_score)) + 34
    cohort_mask = compute_cohort_mask(df_all, elo_cutoff)
    all_idx = np.where(cohort_mask)[0]
    sub_idx = np.where(
        cohort_mask & df_all["Provider"].isin(["Anthropic", "OpenAI", "Google"]).values
    )[0]
    df = df_all.iloc[all_idx].copy().reset_index(drop=True)

    records = []
    for _, r in df.iterrows():
        prov = str(r["Provider"])
        model = str(r["Model"])
        records.append(
            {
                "model": model,
                "provider": prov,
                "pgrp": prov if prov in ("Anthropic", "Google", "OpenAI") else "Other",
                "family": classify_family(model, prov),
                "effort": str(r["Effort"]),
                "api_cost": float(r["Arena Cost"]),
                "score": float(r["Arena Score"]),
                "interval": ([int(r["Arena_CI_Low"]), int(r["Arena_CI_High"])]
                             if r["Source"] == "Observed" else None),
                "anchor_score": float(r["Anchor_Score"]),
                "se": round(float(r["Score_SE"]), 1),
                "cost_lse": round(float(r["Cost_Log_SE"]), 4),
                "source": str(r["Source"]),
            }
        )

    sub20_divs = np.array(
        [float(match_subsidy(df_all["Model"].iloc[i], sub_rules)["Sub_Mult_20"]) for i in sub_idx],
        dtype=float,
    )
    sub100_divs = np.array(
        [float(match_subsidy(df_all["Model"].iloc[i], sub_rules)["Sub_Mult_100"]) for i in sub_idx],
        dtype=float,
    )
    sub200_divs = np.array(
        [float(match_subsidy(df_all["Model"].iloc[i], sub_rules)["Sub_Mult_200"]) for i in sub_idx],
        dtype=float,
    )

    mi_presets = {}
    for mode, score_draws in [("ordered", ordered_draws), ("free", raw_draws)]:
        mi_presets[mode] = {
            "api": build_mi_preset_payload(
                df_all, score_draws, cost_draws, all_idx, np.ones(len(all_idx)), np.geomspace(0.25, 16.0, 110)
            ),
            "sub20": build_mi_preset_payload(
                df_all, score_draws, cost_draws, sub_idx, sub20_divs, np.geomspace(0.012, 13.0, 110)
            ),
            "sub100": build_mi_preset_payload(
                df_all, score_draws, cost_draws, sub_idx, sub100_divs, np.geomspace(0.0045, 1.3, 110)
            ),
            "sub200": build_mi_preset_payload(
                df_all, score_draws, cost_draws, sub_idx, sub200_divs, np.geomspace(0.0045, 1.3, 110)
            ),
        }

    data_json = json.dumps(records, allow_nan=False)
    mi_json = json.dumps(mi_presets, allow_nan=False)
    n_total = len(records)
    n_obs = sum(1 for r in records if r["source"] == "Observed")
    n_obs_sub = sum(1 for r in records if r["source"] == "Observed" and r["pgrp"] != "Other")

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
    .imp-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.85rem 1.4rem;
      align-items: center;
      margin-top: 0.8rem;
      padding-top: 0.8rem;
      border-top: 1px solid var(--border);
      font-size: 0.84rem;
    }}
    .imp-bar select {{
      padding: 0.35rem 0.6rem;
      border: 1px solid #cbd5e1;
      border-radius: 7px;
      background: #ffffff;
      color: var(--text);
      font-size: 0.83rem;
      font-weight: 600;
    }}
    .imp-slider {{
      display: inline-flex;
      align-items: center;
      gap: 0.55rem;
      font-weight: 600;
      color: #334155;
    }}
    .imp-slider input[type="range"] {{ width: clamp(90px, 24vw, 150px); accent-color: var(--accent); }}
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
    #orderNote {{ margin-top: .65rem; line-height: 1.5; }}
    @media (max-width: 620px) {{
      main {{ padding: 0 .7rem; }}
      .card {{ padding: .8rem; }}
      .imp-slider, .imp-bar label {{ flex-wrap: wrap; }}
      .table-head input {{ width: 100%; min-width: 0; }}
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
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <div>
        <h1>Tokenomics: Interactive LLM Value Explorer</h1>
        <p>{n_total} settings at ≥{elo_cutoff:.1f} Elo (≥{MIN_WIN_RATE*100:.0f}% win rate vs. the leader). Estimates use 50% Briefcase Analytical Quality Elo and 50% Presentation Elo.</p>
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
          <label><input type="checkbox" id="showSE" /> Show ±1 SE Error Bars</label>
          <label><input type="checkbox" class="prov-chk" value="Anthropic" checked /> Anthropic</label>
          <label><input type="checkbox" class="prov-chk" value="Google" checked /> Google</label>
          <label><input type="checkbox" class="prov-chk" value="OpenAI" checked /> OpenAI</label>
          <label id="otherProvWrap"><input type="checkbox" class="prov-chk" value="Other" checked /> Other</label>
          <button class="reset-btn" id="resetBtn" type="button">Reset to Defaults</button>
        </div>
      </div>

      <div class="imp-bar">
        <label style="display:inline-flex;align-items:center;gap:0.45rem;font-weight:600;color:#334155;">
          Effort order
          <select id="effortMode">
            <option value="ordered" selected>Ordered, ties allowed</option>
            <option value="free">Unconstrained</option>
          </select>
        </label>
        <div class="imp-slider" title="Scales the extrapolated within-model effort slope relative to the fitted FE estimate (1.00x = empirical FE)">
          <span>Effort-Scaling Slope (β):</span>
          <input type="range" id="slopeMult" min="0.60" max="1.50" step="0.05" value="1.00" />
          <span id="val_slopeMult">1.00x</span>
        </div>
      </div>

      <div class="table-sub" id="orderNote" aria-live="polite"></div>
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
          <label>Gemini 4 Neon / Hydrogen <span id="val_gemini_std">26.1x</span></label>
          <input type="range" id="sl_gemini_std" min="1" max="80" step="0.1" value="26.1" />
        </div>
        <div class="slider-item">
          <label>Gemini 4 Carbon <span id="val_gemini_carbon">8.7x</span></label>
          <input type="range" id="sl_gemini_carbon" min="1" max="80" step="0.1" value="8.7" />
        </div>
        <div class="slider-item">
          <label>ChatGPT Sol / Terra <span id="val_openai_std">21.8x</span></label>
          <input type="range" id="sl_openai_std" min="1" max="80" step="0.1" value="21.8" />
        </div>
        <div class="slider-item">
          <label>ChatGPT Astra 6.3 <span id="val_openai_astra63">52.8x</span></label>
          <input type="range" id="sl_openai_astra63" min="1" max="80" step="0.1" value="52.8" />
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
        <div class="k-label">Frontier Curve (AICc Model Avg)</div>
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
      <p class="table-sub">Arena Score shows the reported or estimated point value. In simulations, value equals mean quality minus the mean fitted frontier at that setting’s cost. The 95% range covers simulated value. Cheaper tie counts simulations in which another setting matches this quality for less. Hover on a measured point for its Arena interval.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th class="num sortable" data-sort="rank" tabindex="0" aria-sort="ascending">Rank<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="model" tabindex="0" aria-sort="none">Model<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="effort" tabindex="0" aria-sort="none">Effort<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="eff_cost" tabindex="0" aria-sort="none">Effective Cost<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="sae" tabindex="0" aria-sort="none">Elo vs. Frontier<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="p_pareto" tabindex="0" aria-sort="none">P(Pareto)<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="tie" tabindex="0" aria-sort="none" title="Share of simulations with an equally good, cheaper alternative">Cheaper tie<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="score" tabindex="0" aria-sort="none">Arena Score<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="quality" tabindex="0" aria-sort="none">Mean quality<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="expected" tabindex="0" aria-sort="none">Frontier Expected<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="ci_lo" tabindex="0" aria-sort="none">95% range<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="source" tabindex="0" aria-sort="none">Source<span class="sort-ind" aria-hidden="true"></span></th>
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
    const MI_PRESETS = {mi_json};
    const COLORS = {{ Anthropic: "#D95F02", Google: "#1B78D0", OpenAI: "#1B9E77", Other: "#7570B3" }};
    const TIER_PRESETS = {{
      sub20:  {{ claude_opus: 58.9, claude_fable: 1.0,  claude_sonnet: 41.9, gemini_std: 26.1, gemini_carbon: 8.7,  openai_std: 9.3,  openai_astra63: 22.5 }},
      sub100: {{ claude_opus: 57.3, claude_fable: 12.3, claude_sonnet: 42.1, gemini_std: 26.1, gemini_carbon: 8.7,  openai_std: 21.8, openai_astra63: 52.8 }},
      sub200: {{ claude_opus: 58.6, claude_fable: 12.3, claude_sonnet: 42.7, gemini_std: 52.2, gemini_carbon: 17.4, openai_std: 22.4, openai_astra63: 53.1 }},
    }};
    const SLIDER_KEYS = ["claude_opus", "claude_fable", "claude_sonnet", "gemini_std", "gemini_carbon", "openai_std", "openai_astra63"];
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
      quality: "desc",
      expected: "desc",
      sae: "desc",
      ci_lo: "desc",
      source: "desc",
      p_pareto: "desc",
      tie: "desc",
    }};

    let currentMode = "api";
    let currentRows = [];
    let currentIsMI = true;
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

    function isDefaultPreset(obsOnly, activeProvs, subs, effortMode, slopeMult) {{
      if (obsOnly) return false;
      if (Math.abs(slopeMult - 1.0) > 0.005) return false;
      const reqProvs = currentMode.startsWith("sub")
        ? ["Anthropic", "Google", "OpenAI"]
        : ["Anthropic", "Google", "OpenAI", "Other"];
      for (const p of reqProvs) {{
        if (!activeProvs.has(p)) return false;
      }}
      if (TIER_PRESETS[currentMode]) {{
        const preset = TIER_PRESETS[currentMode];
        for (const k of SLIDER_KEYS) {{
          if (Math.abs(subs[k] - preset[k]) > 0.05) return false;
        }}
      }}
      return Boolean(MI_PRESETS[effortMode][currentMode]);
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
      // Exact Akaike-weighted (AICc) convex combination of strictly increasing,
      // strictly concave families (matching frontier.py):
      // Semi-Log (k=2), Box-Cox Power Law (k=3, p in [0.0, 0.25]), Shifted Log (k=3)
      const xs = paretoRows.map(r => r.eff_cost);
      const lxs = xs.map(x => Math.log(x));
      const ys = paretoRows.map(r => r.score);
      const n = ys.length;
      const yMean = ys.reduce((a, b) => a + b, 0) / n;
      const tss = ys.reduce((s, y) => s + (y - yMean) ** 2, 0) || 1;

      const slOls = olsFromFeature(lxs, ys);
      const semiCand = {{
        name: "Semi-Log",
        aicc: aiccGauss(slOls.rss, n, 2),
        predict: c => slOls.a + slOls.b * Math.log(c),
      }};
      if (n <= 5) {{
        const rss = ys.reduce((s, y, i) => s + (y - semiCand.predict(xs[i])) ** 2, 0);
        return {{
          weights: [1, 0, 0],
          r2: 1 - rss / tss,
          rmse: Math.sqrt(rss / n),
          summary: "Semi-Log 100%",
          predict: semiCand.predict,
        }};
      }}

      const bcFeat = (c, p) => Math.abs(p) < 1e-5 ? Math.log(c) : (Math.pow(c, p) - 1) / p;
      const pOpt = minimize1D(p => olsFromFeature(xs.map(x => bcFeat(x, p)), ys).rss, 0.0, 0.25, 150);
      const bcOls = olsFromFeature(xs.map(x => bcFeat(x, pOpt)), ys);
      const bcCand = {{
        name: pOpt < -0.005 ? "Sat. Power" : "Power Law",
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
        name: "Shifted Log",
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
      const rss = ys.reduce((s, y, i) => s + (y - predict(xs[i])) ** 2, 0);
      return {{
        weights,
        r2: 1 - rss / tss,
        rmse: Math.sqrt(rss / n),
        summary: `SL ${{(weights[0]*100).toFixed(0)}}% / BC ${{(weights[1]*100).toFixed(0)}}% / ShL ${{(weights[2]*100).toFixed(0)}}%`,
        predict,
      }};
    }}

    function recompute() {{
      const obsOnly = document.getElementById("obsOnly").checked;
      const showSE = document.getElementById("showSE").checked;
      const effortMode = document.getElementById("effortMode").value;
      const slopeMult = parseFloat(document.getElementById("slopeMult").value);
      const activeProvs = new Set(
        Array.from(document.querySelectorAll(".prov-chk:checked")).map(c => c.value)
      );
      const isSub = currentMode.startsWith("sub");
      document.getElementById("obsOnlyLabel").textContent = `Observed Only (n=${{isSub ? N_OBS_SUB : N_OBS_API}})`;
      document.getElementById("otherProvWrap").classList.toggle("hidden", isSub || !RAW_DATA.some(r => r.pgrp === "Other"));
      const subs = getSliderSubs();
      const useMI = isDefaultPreset(obsOnly, activeProvs, subs, effortMode, slopeMult);
      currentIsMI = useMI;
      document.getElementById("effortMode").disabled = !useMI;
      document.getElementById("orderNote").textContent = !useMI
        ? "Custom view uses point estimates only. Reset to restore simulations and effort ordering."
        : effortMode === "ordered"
          ? "Within each model, Low ≤ Medium ≤ High ≤ xHigh ≤ Max. A cheaper tie wins. Persistent and non-reasoning are separate. All {MI_DRAWS:,} simulations include Arena measurement uncertainty."
          : "The same {MI_DRAWS:,} simulations allow quality to fall at higher effort. Costs and Arena measurement uncertainty are unchanged.";

      let rows = RAW_DATA.filter(r => {{
        if (obsOnly && r.source !== "Observed") return false;
        if (!activeProvs.has(r.pgrp)) return false;
        if (isSub && r.pgrp === "Other") return false;
        return true;
      }}).map(r => {{
        let eff_cost = r.api_cost;
        let mult = 1.0;
        if (isSub) {{
          mult = subs[r.family] || 1.0;
          eff_cost = r.api_cost / mult;
        }}
        const baseScore = r.score;
        let adjScore = baseScore;
        if (r.source === "Extrapolated") {{
          adjScore = r.anchor_score + slopeMult * (baseScore - r.anchor_score);
        }}
        return {{ ...r, score: adjScore, eff_cost, mult }};
      }});

      if (rows.length === 0) {{
        currentRows = [];
        document.getElementById("kpiTopModel").textContent = "—";
        document.getElementById("kpiTopSub").textContent = "Select at least one provider";
        document.getElementById("kpiFit").textContent = "—";
        document.getElementById("kpiFitSub").textContent = "No configurations displayed";
        document.getElementById("kpiPareto").textContent = "0 configs";
        document.getElementById("kpiCountSub").textContent = "out of 0 displayed";
        document.getElementById("kpiProv").textContent = "—";
        document.getElementById("kpiProvSub").textContent = "—";
        Plotly.newPlot("chart", [], {{
          xaxis: {{ type: "log", title: isSub ? "Effective Subscription Cost per Arena Benchmark (USD, log scale)" : "API Arena Cost (USD, log scale)", gridcolor: "#e2e8f0", tickprefix: "$" }},
          yaxis: {{ title: "Arena Score (Elo)", gridcolor: "#e2e8f0", range: [{y_min}, {y_max}] }},
          margin: {{ l: 64, r: 24, t: 20, b: 56 }},
          paper_bgcolor: "#ffffff",
          plot_bgcolor: "#ffffff",
        }}, {{ responsive: true, displaylogo: false }});
        renderTable();
        return;
      }}

      // Point-estimate Pareto frontier (for dashed reference line and custom views)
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

      let curveBundle = null;
      if (useMI) {{
        const preset = MI_PRESETS[effortMode][currentMode];
        rows.forEach(r => {{
          const m = preset.rows[r.model + "|" + r.effort];
          r.quality = m.quality;
          r.expected = m.expected;
          r.sae = m.sae;
          r.sae_sd = m.sd;
          r.ci_lo = m.ci_lo;
          r.ci_hi = m.ci_hi;
          r.p_pareto = m.p_pareto;
          r.tie = m.tie;
        }});
        const w = preset.mean_weights;
        curveBundle = {{
          isMI: true,
          gridX: preset.grid_x,
          gridY: preset.curve_mean,
          gridUp: preset.curve_mean.map((y, i) => y + preset.curve_sd[i]),
          gridDn: preset.curve_mean.map((y, i) => y - preset.curve_sd[i]),
          bandName: `Frontier ±1 SD (M=${{preset.n_draws.toLocaleString()}})`,
          lineName: `Mean frontier (SL ${{(w[0]*100).toFixed(0)}}% / BC ${{(w[1]*100).toFixed(0)}}% / ShL ${{(w[2]*100).toFixed(0)}}%)`,
          kpiTitle: `Simulations (n=${{preset.n_draws.toLocaleString()}})`,
          kpiSub: `SL ${{(w[0]*100).toFixed(0)}}% / BC ${{(w[1]*100).toFixed(0)}}% / ShL ${{(w[2]*100).toFixed(0)}}% • RMSE ±${{preset.mean_rmse.toFixed(1)}} Elo`,
          paretoVal: `${{preset.mean_n_pareto.toFixed(1)}} avg`,
          paretoSub: `${{paretoRows.length}} point Pareto out of ${{rows.length}}`,
        }};
      }} else {{
        const fit = fitAkaikeFrontier(paretoRows.length >= 3 ? paretoRows : rows);
        rows.forEach(r => {{
          r.expected = fit.predict(r.eff_cost);
          r.sae = r.score - r.expected;
          r.sae_sd = null;
          r.ci_lo = null;
          r.ci_hi = null;
          r.p_pareto = r.pareto ? 1.0 : 0.0;
        }});
        const minC = Math.min(...rows.map(r => r.eff_cost)) * 0.8;
        const maxC = Math.max(...rows.map(r => r.eff_cost)) * 1.25;
        const gridX = [], gridY = [], gridUp = [], gridDn = [];
        for (let i = 0; i <= 110; i++) {{
          const c = Math.exp(Math.log(minC) + (i / 110) * (Math.log(maxC) - Math.log(minC)));
          const y = fit.predict(c);
          gridX.push(c);
          gridY.push(y);
          gridUp.push(y + fit.rmse);
          gridDn.push(y - fit.rmse);
        }}
        curveBundle = {{
          isMI: false,
          gridX,
          gridY,
          gridUp,
          gridDn,
          bandName: `±1 Frontier RMSE (±${{fit.rmse.toFixed(0)}} Elo)`,
          lineName: `Live AICc-Avg (${{fit.summary}})`,
          kpiTitle: `Live AICc-Avg (R² = ${{fit.r2.toFixed(4)}})`,
          kpiSub: `${{fit.summary}} • RMSE ±${{fit.rmse.toFixed(1)}} Elo`,
          paretoVal: `${{paretoRows.length}} configs`,
          paretoSub: `out of ${{rows.length}} displayed`,
        }};
      }}

      rows.sort((a, b) => b.sae - a.sae);
      rows.forEach((r, idx) => r.rank = idx + 1);
      currentRows = rows;

      if (rows.length > 0) {{
        const top = rows[0];
        document.getElementById("kpiTopModel").textContent = `${{top.model}} (${{top.effort}})`;
        const ciStr = useMI ? ` (±${{top.sae_sd.toFixed(1)}} SD)` : "";
        document.getElementById("kpiTopSub").textContent = `${{top.sae >= 0 ? "+" : ""}}${{top.sae.toFixed(1)}}${{ciStr}} Elo vs. frontier • Score ${{fmtScore(top.score, top.source)}}`;
        document.getElementById("kpiFit").textContent = curveBundle.kpiTitle;
        document.getElementById("kpiFitSub").textContent = curveBundle.kpiSub;
        document.getElementById("kpiPareto").textContent = curveBundle.paretoVal;
        document.getElementById("kpiCountSub").textContent = curveBundle.paretoSub;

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

      renderPlot(rows, paretoRows, curveBundle, showSE, isSub);
      renderTable();
    }}

    function fmtCost(c) {{
      if (c < 0.01) return "$" + c.toFixed(4);
      if (c < 0.1) return "$" + c.toFixed(4);
      return "$" + c.toFixed(2);
    }}

    function fmtScore(s, src) {{
      return src === "Observed" ? String(Math.round(s)) : s.toFixed(1);
    }}

    function renderPlot(rows, paretoRows, curveBundle, showSE, isSub) {{
      const traces = [
        {{
          x: [...curveBundle.gridX, ...[...curveBundle.gridX].reverse()],
          y: [...curveBundle.gridUp, ...[...curveBundle.gridDn].reverse()],
          fill: "toself",
          fillcolor: "rgba(203, 213, 225, 0.38)",
          line: {{ color: "transparent" }},
          name: curveBundle.bandName,
          hoverinfo: "skip",
          type: "scatter",
        }},
        {{
          x: curveBundle.gridX,
          y: curveBundle.gridY,
          mode: "lines",
          line: {{ color: "#1E293B", width: 2.5 }},
          name: curveBundle.lineName,
          hoverinfo: "skip",
        }},
        {{
          x: paretoRows.map(r => r.eff_cost),
          y: paretoRows.map(r => r.score),
          mode: "lines",
          line: {{ color: "#0F766E", width: 1.6, dash: "dash" }},
          name: `Point Pareto (${{paretoRows.length}})`,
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
              `Provider: ${{r.provider}} | ${{r.source}}` +
              (r.interval ? `<br>Arena 95% CI ${{r.interval[0]}}–${{r.interval[1]}}`
                          : ` (±${{r.se.toFixed(1)}} Elo, ±${{(r.cost_lse * 100).toFixed(0)}}% cost SE)`) + "<br>" +
              (curveBundle.isMI ? `Mean quality ${{r.quality.toFixed(1)}} Elo<br>` : "") +
              `Arena Score: <b>${{fmtScore(r.score, r.source)}}</b> (Expected: ${{r.expected.toFixed(1)}})<br>` +
              `Elo vs. Frontier: <b>${{r.sae >= 0 ? "+" : ""}}${{r.sae.toFixed(1)}}</b>` +
              (r.sae_sd !== null ? ` ± ${{r.sae_sd.toFixed(1)}} SD (95% range: [${{r.ci_lo >= 0 ? "+" : ""}}${{r.ci_lo.toFixed(1)}}, ${{r.ci_hi >= 0 ? "+" : ""}}${{r.ci_hi.toFixed(1)}}])` : "") +
              ` • Rank #${{r.rank}}<br>` +
              `Effective Cost: <b>${{fmtCost(r.eff_cost)}}</b>` +
              (isSub ? ` (API ${{fmtCost(r.api_cost)}} / ${{r.mult.toFixed(1)}}x)` : "") +
              (curveBundle.isMI
                ? `<br>Cheaper tie: ${{(r.tie * 100).toFixed(1)}}% • P(Pareto): <b>${{(r.p_pareto * 100).toFixed(1)}}%</b>`
                : (r.pareto ? "<br><b>★ Point Pareto Frontier</b>" : ""))
            ),
            hoverinfo: "text",
          }};
          if (showSE) {{
            trace.error_y = {{
              type: "data",
              array: sub.map(r => r.se),
              visible: true,
              color: COLORS[pgrp],
              thickness: 1.1,
              width: 3,
              opacity: 0.5,
            }};
            if (!isObs) trace.error_x = {{
              type: "data",
              symmetric: false,
              array: sub.map(r => r.eff_cost * (Math.exp(r.cost_lse) - 1)),
              arrayminus: sub.map(r => r.eff_cost * (1 - Math.exp(-r.cost_lse))),
              visible: true,
              color: COLORS[pgrp],
              thickness: 1.0,
              width: 2.5,
              opacity: 0.42,
            }};
          }}
          traces.push(trace);
        }}
      }}

      const xTitle = isSub
        ? "Effective Subscription Cost per Arena Benchmark (USD, log scale)"
        : "API Arena Cost (USD, log scale)";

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
        case "quality":
          cmp = (a.quality ?? a.score) - (b.quality ?? b.score);
          break;
        case "expected":
          cmp = a.expected - b.expected;
          break;
        case "sae":
          cmp = a.sae - b.sae;
          break;
        case "ci_lo":
          cmp = (a.ci_lo ?? a.sae) - (b.ci_lo ?? b.sae);
          break;
        case "source":
          cmp = sourceRank(a.source) - sourceRank(b.source);
          if (cmp === 0) cmp = a.source.localeCompare(b.source, undefined, {{ sensitivity: "base" }});
          break;
        case "tie":
          cmp = (a.tie ?? 0) - (b.tie ?? 0);
          break;
        case "p_pareto":
          cmp = a.p_pareto - b.p_pareto;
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

    function fmtSigned(v) {{
      return (v >= 0 ? "+" : "") + v.toFixed(1);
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
      const modeTag = currentIsMI ? "{MI_DRAWS:,} simulations" : "Live Akaike-averaged frontier (custom view)";
      if (meta) {{
        meta.textContent = q
          ? `Showing ${{sorted.length}} of ${{currentRows.length}} configs • ${{modeTag}} • Click any column header to sort`
          : `${{currentRows.length}} configs • ${{modeTag}} • Click any column header to sort`;
      }}

      if (!sorted.length) {{
        document.getElementById("tableBody").innerHTML =
          '<tr><td colspan="13" style="text-align:center;color:var(--muted);padding:1.25rem;">No matching configurations</td></tr>';
        return;
      }}

      document.getElementById("tableBody").innerHTML = sorted.map(r => {{
        const ciCell = r.ci_lo !== null
          ? `[${{fmtSigned(r.ci_lo)}}, ${{fmtSigned(r.ci_hi)}}]`
          : '<span class="muted">—</span>';
        const parCell = currentIsMI
          ? (r.p_pareto >= 0.5
              ? `<span class="badge b-par">${{(r.p_pareto * 100).toFixed(1)}}%</span>`
              : `<span class="muted">${{(r.p_pareto * 100).toFixed(1)}}%</span>`)
          : (r.pareto ? '<span class="badge b-par">Pareto</span>' : "");
        return `
          <tr>
            <td class="num">${{r.rank}}</td>
            <td><b>${{r.model}}</b></td>
            <td>${{r.effort}}</td>
            <td class="num">${{fmtCost(r.eff_cost)}}</td>
            <td class="num ${{r.sae >= 0 ? "pos" : "neg"}}">${{fmtSigned(r.sae)}}</td>
            <td class="num">${{parCell}}</td>
            <td class="num">${{currentIsMI ? (100 * r.tie).toFixed(1) + "%" : "—"}}</td>
            <td class="num">${{fmtScore(r.score, r.source)}}</td>
            <td class="num">${{currentIsMI ? r.quality.toFixed(1) : "—"}}</td>
            <td class="num">${{r.expected.toFixed(1)}}</td>
            <td class="num">${{ciCell}}</td>
            <td><span class="badge ${{r.source === "Observed" ? "b-obs" : "b-est"}}">${{r.source}}</span></td>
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
    document.getElementById("showSE").addEventListener("change", recompute);
    document.getElementById("effortMode").addEventListener("change", recompute);
    document.getElementById("slopeMult").addEventListener("input", e => {{
      document.getElementById("val_slopeMult").textContent = parseFloat(e.target.value).toFixed(2) + "x";
      recompute();
    }});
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
      document.getElementById("effortMode").value = "ordered";
      document.getElementById("slopeMult").value = 1.0;
      document.getElementById("val_slopeMult").textContent = "1.00x";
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
    print(f"Wrote {OUT_HTML.relative_to(ROOT)} ({len(records)} configs + {sum(map(len, mi_presets.values()))} simulation presets embedded)")


if __name__ == "__main__":
    main()
