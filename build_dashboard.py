"""Build the public explorer from the same AA snapshot and fit as the workbooks."""

import json
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd

from aa import AGE_LIMIT_MONTHS
from analyze import GROUP_COLORS, PROVIDER_COLORS, load_dataset, rank_settings
from analyze_subscriptions import SUBSIDY_PATH, TIERS, match_subsidy, plan_pool
from frontier import BUDGET_HIGH, BUDGET_LOW

ROOT = Path(__file__).resolve().parent
OUT_HTML = ROOT / "docs" / "index.html"
EFFORTS = ["unspecified", "non-reasoning", "minimal", "low", "medium", "high", "xhigh", "max", "persistent"]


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
    df, refs = load_dataset()
    df, fit = rank_settings(df)
    y_min = float(np.floor(df.Score.min() / 25) * 25 - 5)
    y_max = float(np.ceil(df.Score.max() / 25) * 25 + 5)
    rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
    plans = plan_pool(df, rules, include_extra=True).set_index("AA ID")
    presets = {f"sub{tier}": {} for tier in TIERS}
    families = {}
    records = []
    for _, r in df.iterrows():
        model = r.Model
        family = classify_family(model, r.Provider)
        plan = r["AA ID"] in plans.index
        extra = plan and bool(plans.at[r["AA ID"], "Additional"])
        if plan:
            rule = match_subsidy(model, rules)
            families.setdefault(family, set()).add(
                model + ("*" if extra and not ((plans.Model == model) & ~plans.Additional).any() else "")
            )
            for tier in TIERS:
                multiple = float(rule[f"Sub_Mult_{tier}"])
                if presets[f"sub{tier}"].setdefault(family, multiple) != multiple:
                    raise ValueError(f"Conflicting subscription prices in {family}")
        records.append(
            {
                "id": r["AA ID"],
                "model": escape(model),
                "provider": escape(r.Provider),
                "pgrp": r.PGrp,
                "family": family,
                "effort": escape(r.Effort),
                "api_cost": r.Cost,
                "score": r.Score,
                "share": r["Budget Share"],
                "released": r.Released,
                "profile": escape(r.Profile),
                "plan": plan,
                "extra": extra,
            }
        )

    sliders = []
    for family, models in families.items():
        multiple = presets["sub100"][family]
        title = escape(" / ".join(sorted(models)))
        sliders.append(f"""
        <div class="slider-item">
          <label for="sl_{family}">{title} <span id="val_{family}">{multiple:.1f}x</span></label>
          <input type="range" id="sl_{family}" min="1" max="80" step="0.1" value="{multiple}" />
        </div>""")
    slider_html = "".join(sliders).lstrip("\n")
    provider_html = "\n".join(
        f'          <label><input type="checkbox" class="prov-chk" value="{p}" checked /> {p}</label>'
        for p in PROVIDER_COLORS
    )
    weights_html = "".join(
        f'<tr><td>{row.Benchmark}</td><td class="num">{row["Average Score"]:.2f}</td>'
        f'<td class="num">${row["Average Cost"]:.4f}</td><td class="num">{row.Weight:.2%}</td></tr>'
        for _, row in refs.sort_values("Weight", ascending=False).iterrows()
    )
    data_json = json.dumps(records, allow_nan=False).replace("<", r"\u003c")
    tier_json = json.dumps(presets, allow_nan=False)
    n_total = len(records)
    date = pd.Timestamp(df.Snapshot.iloc[0])
    results_date = f"{date:%B} {date.day}, {date.year}"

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
    header p {{ margin: 0.2rem 0 0; color: #cbd5e1; font-size: 0.9rem; max-width: 96ch; }}
    header a {{
      color: #5eead4;
      text-decoration: none;
      font-weight: 600;
      font-size: 0.88rem;
      margin-left: 1rem;
    }}
    header a:hover {{ text-decoration: underline; }}
    header p a {{ margin: 0; font-size: inherit; }}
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
    .toggles input {{ margin: 0; accent-color: var(--accent); }}
    .toggles .direct {{ color: var(--accent); font-weight: 650; min-height: 32px; }}
    .legend-note {{ color: #475569; font-size: .82rem; margin: .35rem 0 0; }}
    .legend-note b {{ color: #0f172a; }}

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
    #chart {{ width: 100%; height: 575px; overflow: clip; }}
    @media (max-width: 720px) {{
      header {{ padding: 1rem; }}
      header a {{ margin: 0 1rem 0 0; }}
      .btn-group {{ display: grid; grid-template-columns: 1fr 1fr; width: 100%; }}
      .mode-btn {{ min-height: 42px; padding-inline: .3rem; }}
      .toggles {{ gap: .4rem .9rem; justify-content: space-between; }}
      .toggles label {{ min-height: 34px; }}
      #chart {{ height: 420px; }}
      .kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .5rem; }}
      .kpi {{ padding: .7rem; }}
      .kpi .k-label {{ font-size: .68rem; }}
      .kpi .k-val {{ font-size: 1rem; }}
    }}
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
    .effort-wrap {{ overflow-x: auto; margin-top: .75rem; }}
    .effort-wrap tbody th {{ position: static; background: none; color: var(--text); border-bottom-color: #f1f5f9; }}
    .effort-wrap .badge {{ margin-right: -.45rem; font-size: inherit; font-weight: 700; }}
    .hidden {{ display: none !important; }}
    .phone-sort, .phone-list, .ranking-info, .pareto-star {{ display: none; }}
    @media (max-width: 720px) {{
      .effort-wrap table, .effort-wrap thead, .effort-wrap tbody {{ display: block; }}
      .effort-wrap tr {{ display: grid; grid-template-columns: repeat(var(--columns), minmax(54px, 1fr)); }}
      .effort-wrap th, .effort-wrap td {{ padding: .4rem .35rem; }}
      .effort-wrap td {{ padding-bottom: .6rem; }}
      .effort-wrap thead th:first-child {{ display: none; }}
      .effort-wrap tbody th {{ grid-column: 1 / -1; padding: .6rem .35rem 0; border: 0; }}
      .effort-wrap .badge {{ margin-right: -.35rem; padding-inline: .35rem; }}
      .ranking-panel {{
        display: grid;
        grid-template-columns: 1fr auto;
        align-items: center;
        grid-template-areas: "title title" "help help" "search search" "filter sort" "list list";
        padding: .85rem 1rem 0;
      }}
      .ranking-panel .table-wrap {{ display: none; }}
      .ranking-panel .table-head, .ranking-panel .table-filters {{ display: contents; }}
      .ranking-title {{ grid-area: title; display: flex; align-items: center; gap: .65rem; }}
      #tableMeta {{ margin: 0; font-size: .82rem; font-variant-numeric: tabular-nums; }}
      #tableMeta span {{ display: none; }}
      .ranking-info, #reverseSort {{
        display: grid;
        place-items: center;
        width: 44px;
        height: 44px;
        margin-right: -.7rem;
        background: none;
        border: 0;
        color: #475569;
        cursor: pointer;
      }}
      .ranking-info {{ margin-left: auto; }}
      .ranking-info[aria-expanded="true"] {{ color: var(--accent); }}
      #rankingHelp {{ grid-area: help; margin: .2rem 0 .75rem; color: #475569; }}
      .ranking-panel:has(.ranking-info[aria-expanded="false"]) #rankingHelp {{ display: none; }}
      #searchBox {{
        grid-area: search;
        width: 100%;
        min-width: 0;
        margin: .45rem 0 .15rem;
        min-height: 44px;
        font: inherit;
        font-size: 1rem;
        background: var(--bg);
        color: var(--text);
        border-color: var(--border);
      }}
      #searchBox::placeholder {{ color: var(--muted); }}
      .table-filters label, .phone-sort {{
        display: flex;
        align-items: center;
        color: #475569;
        font-size: .86rem;
        min-height: 48px;
      }}
      .table-filters label {{ grid-area: filter; justify-self: start; gap: .3rem; cursor: pointer; }}
      #paretoOnly {{ width: 1rem; height: 1rem; margin: 0 .15rem 0 0; accent-color: var(--accent); }}
      .pareto-star {{ display: inline-block; color: var(--accent); width: .86rem; height: .86rem; }}
      .phone-sort {{ grid-area: sort; }}
      #phoneSort {{
        font: inherit;
        max-width: 38vw;
        min-height: 44px;
        color: var(--text);
        font-weight: 600;
        border: 0;
        background: transparent;
        cursor: pointer;
        text-align-last: right;
      }}
      #reverseSort[data-direction="desc"] svg {{ transform: rotate(180deg); }}
      .phone-list {{ display: block; grid-area: list; min-width: 0; font-variant-numeric: tabular-nums; }}
      .phone-list details {{ border-top: 1px solid var(--border); }}
      .phone-list summary {{
        display: grid;
        grid-template-columns: 1.2rem minmax(0, 1fr) auto 1rem;
        grid-template-areas: "rank model value arrow" "rank meta meta arrow";
        gap: .28rem .62rem;
        align-items: baseline;
        cursor: pointer;
        list-style: none;
        -webkit-tap-highlight-color: rgba(15, 118, 110, .08);
        padding: 1rem 0;
        line-height: 1.35;
      }}
      .phone-list summary::-webkit-details-marker {{ display: none; }}
      .entry-rank {{ grid-area: rank; color: var(--muted); font-size: .86rem; }}
      .entry-model {{ grid-area: model; font-size: 1rem; letter-spacing: -.015em; font-weight: 600; }}
      .entry-model .pareto-star {{ margin-left: .32rem; vertical-align: -.02rem; }}
      .entry-value {{ grid-area: value; font-size: 1rem; font-weight: 650; white-space: nowrap; }}
      .entry-meta {{
        grid-area: meta;
        display: flex;
        flex-wrap: wrap;
        gap: .2rem .5rem;
        font-size: .875rem;
        color: #526277;
      }}
      .entry-meta b {{ font-weight: 500; color: #334155; }}
      .entry-meta i {{ margin: 0 .3rem; font-style: normal; color: #94a3b8; }}
      .entry-score {{ margin-left: auto; white-space: nowrap; }}
      .entry-arrow {{ grid-area: arrow; align-self: center; color: var(--muted); }}
      .phone-list details[open] .entry-arrow {{ transform: rotate(180deg); }}
      .phone-list dl {{
        display: grid;
        grid-template-columns: 1fr auto;
        gap: .45rem .65rem;
        margin: 0 1.55rem 1rem 1.82rem;
        font-size: .875rem;
      }}
      .phone-list dt {{ color: #526277; }}
      .phone-list dd {{ margin: 0; text-align: right; font-weight: 500; }}
      .phone-list p {{ text-align: center; color: var(--muted); padding: 1rem 0; }}
      .ranking-panel :focus-visible {{ outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 5px; }}
    }}
    @media (max-width: 389px) {{
      .ranking-panel {{ padding-inline: .75rem; }}
      .entry-meta {{ font-size: .82rem; }}
      .entry-meta i {{ margin: 0 .2rem; }}
    }}
    @media (max-width: 359px) {{
      .effort-wrap table {{ font-size: .7rem; }}
      .effort-wrap th, .effort-wrap td {{ padding-inline: .2rem; }}
      .effort-wrap .badge {{ margin-right: -.2rem; padding-inline: .2rem; }}
      .phone-list summary {{ column-gap: .4rem; }}
      .entry-model, .entry-value {{ font-size: .935rem; }}
      .phone-list dl {{ font-size: .82rem; }}
      .phone-list dl {{ margin-inline: 1.6rem 1.3rem; }}
    }}
    .slider-item label {{ gap: .5rem; }}
    .slider-item span {{ white-space: nowrap; }}
    .method {{ color: #475569; font-size: .88rem; }}
    .method summary {{ cursor: pointer; color: var(--text); font-weight: 650; }}
    .method table {{ max-width: 780px; }}
    .method p {{ max-width: 95ch; }}
    .method a, .ranking-panel a {{ color: var(--accent); }}
    .budget {{ display:flex; gap:.65rem 1rem; align-items:center; flex-wrap:wrap; margin-top:.85rem; border-top:1px solid var(--border); padding-top:.85rem; font-size:.88rem; }}
    #budgetCap {{ flex:1 1 125px; min-width:100px; accent-color:var(--accent); }}
    #budgetResult {{ color:#115e59; font-weight:600; }}
    #budgetAmount {{ min-width:4em; display:inline-block; font-variant-numeric:tabular-nums; }}
    .budget button {{ padding:.35rem .6rem; border:1px solid var(--border); background:var(--bg); color:var(--accent); border-radius:6px; cursor:pointer; }}
    .budget button:hover {{ background:#ccfbf1; }}
    .effort-wrap table {{ min-width:fit-content; }}
    .effort-wrap th {{ white-space:normal; }}
    .entry-model {{ overflow-wrap:anywhere; }}
    .kpi {{ overflow-wrap:anywhere; }}
    .muted {{ color:#64748b; }}
    .star-note {{ color:#875415; }}
    @media(max-width:720px) {{
      main {{ padding:0 .6rem; margin-top:.75rem; }}
      .card {{ padding:.8rem; }}
      .ranking-panel {{ padding-bottom:0; }}
      .effort-wrap table {{ min-width:calc(64px * var(--columns)); }}
      .effort-wrap td, .effort-wrap th {{ font-size:.76rem; }}
      .effort-wrap th {{ overflow-wrap:anywhere; }}
      #budgetResult {{ flex-basis:100%; }}
      .method td,.method th {{ padding:.45rem .2rem; font-size:.75rem; white-space:normal; }}
      .method td:first-child {{ overflow-wrap:anywhere; }}
    }}
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <div>
        <h1>Tokenomics · Model value explorer</h1>
        <p>{results_date} · {n_total} settings across {df.Model.nunique()} models released in the last {AGE_LIMIT_MONTHS} months</p>
        <p>Quality combines nine <a href="https://artificialanalysis.ai/evaluations" target="_blank" rel="noopener">Artificial Analysis</a> benchmarks. The ${BUDGET_LOW:.2f}–${BUDGET_HIGH:g} fit subtracts <b>{fit.slope:.2f} points</b> per cost doubling. <a href="#method">How it works</a></p>
      </div>
      <div>
        <a href="#ranking">Rankings ↓</a>
        <a href="https://github.com/masonpetrosky/tokenomics" target="_blank">GitHub</a>
        <a href="https://github.com/masonpetrosky/tokenomics/blob/main/SUBSCRIPTIONS.md" target="_blank">Subscription report</a>
      </div>
    </div>
  </header>

  <main>
    <section class="card">
      <div class="mode-bar">
        <div class="btn-group" id="modeButtons">
          <button class="mode-btn active" data-mode="api">API pricing</button>
          <button class="mode-btn" data-mode="sub20">$20/mo</button>
          <button class="mode-btn" data-mode="sub100">$100/mo</button>
          <button class="mode-btn" data-mode="sub200">$200/mo</button>
        </div>
        <div class="toggles">
{provider_html}
          <label id="otherProvWrap"><input type="checkbox" class="prov-chk" value="Other" checked /> Other</label>
          <label class="direct hidden" id="extraWrap"><input type="checkbox" id="extraPlans" /> Include {plans.Additional.sum()} unverified settings</label>
          <button class="reset-btn" id="resetBtn" type="button">Reset to Defaults</button>
        </div>
      </div>

      <p id="planNote" class="legend-note hidden">Estimated costs assume full use. Settings marked * use model-level allowances and may be unavailable.</p>
      <details id="subControls" class="method hidden" style="margin-top:.6rem">
        <summary>Adjust plan multipliers</summary>
        <div class="sliders-grid">
{slider_html}
        </div>
      </details>
    </section>

    <section class="kpis">
      <div class="kpi">
        <div class="k-label">Best value</div>
        <div class="k-val" id="kpiTopModel">—</div>
        <div class="k-sub" id="kpiTopSub">—</div>
      </div>
      <div class="kpi">
        <div class="k-label">Highest quality</div>
        <div class="k-val" id="kpiScore">—</div>
        <div class="k-sub" id="kpiScoreSub">—</div>
      </div>
      <div class="kpi">
        <div class="k-label">Pareto frontier</div>
        <div class="k-val" id="kpiPareto">—</div>
        <div class="k-sub" id="kpiCountSub">—</div>
      </div>
      <div class="kpi">
        <div class="k-label">Highest mean value</div>
        <div class="k-val" id="kpiProv">—</div>
        <div class="k-sub" id="kpiProvSub">—</div>
      </div>
    </section>

    <section class="card">
      <div id="chart"></div>
      <p class="legend-note" id="plotNote"></p>
      <div class="budget" id="budgetPanel">
        <label for="budgetCap">Budget per task <b id="budgetAmount">$1.00</b></label>
        <input type="range" min="{BUDGET_LOW*100:g}" max="{BUDGET_HIGH*100:g}" value="100" id="budgetCap" aria-label="API budget in cents per task" />
        <button type="button" data-cap="42">$0.42</button><button type="button" data-cap="43">$0.43</button>
        <span id="budgetResult" aria-live="polite"></span>
      </div>
    </section>

    <section class="card ranking-panel" id="ranking">
      <svg width="0" height="0" style="position:absolute" aria-hidden="true">
        <symbol id="paretoStar" viewBox="0 0 24 24">
          <path fill="currentColor" d="M12 1.5l3.22 6.82 7.48 1.02-5.47 5.18 1.36 7.38L12 18.3l-6.59 3.6 1.36-7.38L1.3 9.34l7.48-1.02z"/>
        </symbol>
      </svg>
      <div class="table-head">
        <div class="ranking-title">
          <h3 style="margin:0;font-size:1.05rem;">Value ranking</h3>
          <div class="table-sub" id="tableMeta" aria-live="polite"></div>
          <button type="button" class="ranking-info" aria-label="About value and Pareto efficiency" aria-expanded="false" aria-controls="rankingHelp">
            <svg aria-hidden="true" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">
              <circle cx="12" cy="12" r="9.5"/><path d="M12 11v5m0-9v.25"/>
            </svg>
          </button>
        </div>
        <div class="table-filters">
          <label><input type="checkbox" id="paretoOnly" /><svg class="pareto-star" aria-hidden="true"><use href="#paretoStar"/></svg>Pareto only</label>
          <input type="search" aria-label="Search settings" id="searchBox" placeholder="Model, provider or effort" />
        </div>
      </div>
      <p id="rankingHelp" class="table-sub">Value subtracts {fit.slope:.2f} points per cost doubling relative to $1. “Vs. fit” shows quality above or below the line at that price. A Pareto setting has no cheaper match or stronger option at the same price. Search and Pareto only preserve ranks.</p>
      <div class="phone-sort">
        <select id="phoneSort" aria-label="Sort by"></select>
        <button type="button" id="reverseSort" aria-label="Reverse sort order">
          <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 20V4m-6 6 6-6 6 6"/>
          </svg>
        </button>
      </div>
      <div class="phone-list" id="phoneList"></div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th class="num sortable" data-sort="rank" tabindex="0" aria-sort="ascending">Rank<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="model" tabindex="0" aria-sort="none">Model<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="effort" tabindex="0" aria-sort="none">Effort<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="eff_cost" tabindex="0" aria-sort="none">$/task<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="value" tabindex="0" aria-sort="none">Value<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="pareto" tabindex="0" aria-sort="none">Pareto<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="score" tabindex="0" aria-sort="none">Quality<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="sae" tabindex="0" aria-sort="none">Vs. fit<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="share" tabindex="0" aria-sort="none" title="Share of fitted API budgets">API budget share<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="provider" tabindex="0" aria-sort="none">Provider<span class="sort-ind" aria-hidden="true"></span></th>
            </tr>
          </thead>
          <tbody id="tableBody"></tbody>
        </table>
      </div>
    </section>

    <section class="card" id="effortPanel">
      <h3 style="margin:0;font-size:1.05rem;">Efforts within each model</h3>
      <p class="table-sub">The highest value in each row is highlighted. All efforts use the same points per doubling as the main ranking.</p>
      <div class="effort-wrap"><table id="effortTable"></table></div>
    </section>
    <details class="card method" id="method">
      <summary>How quality, cost and value are calculated</summary>
      <p>We use settings with complete scores and positive task costs on all nine benchmarks. On each update we rescale each test so the average across the {n_total} settings is 100. A test’s weight is proportional to its average cost per task. The API price averages one task from each test.</p>
      <table>
        <thead><tr><th>Benchmark</th><th class="num">Mean score</th><th class="num">$/task</th><th class="num">Weight</th></tr></thead>
        <tbody>{weights_html}</tbody>
      </table>
      <p>We fit a straight line to the best quality affordable from ${BUDGET_LOW:.2f} to ${BUDGET_HIGH:g} per task. Each doubling of the budget counts equally. API budget share is the percentage of that log budget range where the setting offers the best affordable quality. A setting can be efficient and have zero share. We still rank it.</p>
      <p>Value = quality − {fit.slope:.2f} × log₂(price in dollars). Filtered views and subscriptions keep this same API rate. Each plan divides API cost by the selected multiplier and centers its line on the plan’s efficient settings. The budget control only shows the best quality you can afford.</p>
      <p><a href="https://github.com/masonpetrosky/tokenomics#methodology" target="_blank" rel="noopener">Full methodology and data</a></p>
    </details>
  </main>

  <script>
    const RAW_DATA = {data_json};
    const COLORS = {json.dumps(GROUP_COLORS)};
    const TIER_PRESETS = {tier_json};
    const SLIDER_KEYS = Object.keys(TIER_PRESETS.sub100);

    const EFFORT_ORDER = {json.dumps({effort: i for i, effort in enumerate(EFFORTS)})};
    const DEFAULT_SORT_DIR = {{
      rank: "asc",
      model: "asc",
      provider: "asc",
      share: "desc",
      effort: "desc",
      eff_cost: "asc",
      score: "desc",
      value: "desc",
      sae: "desc",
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

    const SLOPE = {float(fit.slope)!r};
    const API_INTERCEPT = {float(fit.intercept)!r};
    const $ = id => document.getElementById(id);
    const fmtScore = x => x.toFixed(2);
    const fmtShare = r => (100*r.share).toFixed(2) + "%";
    const nameOf = r => r.model + (r.effort === "unspecified" ? "" : " " + effortLabel(r.effort));
    const effortLabel = e => e === "xhigh" ? "xHigh" : e.charAt(0).toUpperCase() + e.slice(1);
    const extraTag = r => r.extra && currentMode !== "api" ? ' <span class="star-note">*</span>' : "";


    function updateBudget() {{
      const cap = Number($("budgetCap").value) / 100;
      const best = currentRows.filter(r => r.api_cost <= cap)
        .sort((a,b) => b.score-a.score || a.api_cost-b.api_cost)[0];
      $("budgetAmount").textContent = "$" + cap.toFixed(2);
      $("budgetCap").setAttribute("aria-valuetext", "$" + cap.toFixed(2) + " per task");
      $("budgetResult").innerHTML = best
        ? "Best quality · " + nameOf(best) + " · " + fmtScore(best.score) + " at " + fmtCost(best.api_cost)
        : "No selected setting fits this budget";
    }}

    function renderEfforts(rows) {{
      const models = new Map();
      for (const r of rows) {{
        if (!models.has(r.model)) models.set(r.model, new Map());
        models.get(r.model).set(r.effort, r);
      }}
      const choices = [...models].filter(([,efforts]) => efforts.size > 1);
      $("effortPanel").classList.toggle("hidden", !choices.length);
      const cols = [...new Set(choices.flatMap(([,efforts]) => [...efforts.keys()]))]
        .sort((a,b) => effortRank(a)-effortRank(b));
      const table = $("effortTable");
      table.style.setProperty("--columns", Math.max(1,cols.length));
      table.innerHTML = '<thead><tr><th>Model</th>' + cols.map(c => '<th class="num">' +
        effortLabel(c) + '</th>').join("") + '</tr></thead><tbody>' +
        choices.map(([model, efforts]) => {{
          const max = Math.max(...[...efforts.values()].map(r => r.value));
          return '<tr><th scope="row">' + model + '</th>' + cols.map(c => {{
            const r = efforts.get(c);
            if (!r) return '<td class="num muted">—</td>';
            const label = fmtScore(r.value) + extraTag(r);
            return '<td class="num">' + (r.value === max ? '<b class="badge b-par">' +
              label + '</b>' : label) + '</td>';
          }}).join("") + '</tr>';
        }}).join("") + '</tbody>';
    }}

    function recompute() {{
      const active = new Set(Array.from(document.querySelectorAll(".prov-chk:checked")).map(c => c.value));
      const isSub = currentMode.startsWith("sub");
      const extra = $("extraPlans").checked;
      $("otherProvWrap").classList.toggle("hidden", isSub);
      $("extraWrap").classList.toggle("hidden", !isSub);
      $("planNote").classList.toggle("hidden", !isSub);
      $("budgetPanel").classList.toggle("hidden", isSub);
      $("plotNote").textContent = isSub
        ? "The plan line keeps the API rate of " + SLOPE.toFixed(2) + " points per doubling. Effective cost assumes full use of the plan."
        : "The shaded area is the ${BUDGET_LOW:.2f}–${BUDGET_HIGH:g} fitting range. Steps show the best quality affordable from the selected providers. API shares use the full market.";
      const subs = getSliderSubs();
      const rows = RAW_DATA.filter(r => active.has(r.pgrp) && (!isSub || (r.plan && (!r.extra || extra))))
        .map(r => {{
          const mult = isSub ? subs[r.family] : 1;
          const eff_cost = r.api_cost / mult;
          return {{ ...r, eff_cost, mult, value: r.score - SLOPE * Math.log2(eff_cost) }};
        }});
      if (!rows.length) {{
        currentRows = [];
        ["kpiTopModel","kpiScore","kpiPareto","kpiProv","kpiCountSub","kpiScoreSub","kpiProvSub"]
          .forEach(id => $(id).textContent = "—");
        $("kpiTopSub").textContent = "Select at least one provider";
        if (window.Plotly) Plotly.purge("chart");
        $("chart").textContent = "No providers selected";
        renderTable();
        updateBudget();
        renderEfforts(rows);
        return;
      }}

      for (const r of rows) {{
        r.pareto = !rows.some(t =>
          (t.eff_cost < r.eff_cost && t.score >= r.score) ||
          (t.eff_cost === r.eff_cost && t.score > r.score));
      }}
      const efficient = rows.filter(r => r.pareto).sort((a,b) => a.eff_cost-b.eff_cost);
      const paretoRows = efficient.filter((r,i) => !i || r.eff_cost !== efficient[i-1].eff_cost);
      const intercept = isSub ? efficient.reduce((a,r) => a+r.value,0)/efficient.length : API_INTERCEPT;
      rows.sort((a,b) => b.value-a.value || b.score-a.score || a.model.localeCompare(b.model));
      rows.forEach((r,i) => {{
        r.expected = intercept + SLOPE * Math.log2(r.eff_cost);
        r.sae = r.value - intercept;
        r.rank = i && r.value === rows[i-1].value ? rows[i-1].rank : i+1;
      }});
      currentRows = rows;
      const minC = Math.min(...rows.map(r => r.eff_cost), isSub ? Infinity : {BUDGET_LOW}) * .8;
      const maxC = Math.max(...rows.map(r => r.eff_cost), isSub ? 0 : {BUDGET_HIGH}) * 1.25;
      const gridX = Array.from({{length:111}}, (_,i) => minC * (maxC/minC) ** (i/110));
      const gridY = gridX.map(c => intercept + SLOPE*Math.log2(c));

      const top = rows[0], best = paretoRows.at(-1);
      $("kpiTopModel").innerHTML = nameOf(top) + extraTag(top);
      $("kpiTopSub").textContent = fmtScore(top.value) + " value · " + fmtCost(top.eff_cost) + " per task";
      $("kpiScore").textContent = fmtScore(best.score);
      $("kpiScoreSub").innerHTML = nameOf(best) + extraTag(best) + " · " + fmtCost(best.eff_cost);
      $("kpiPareto").textContent = efficient.length + " of " + rows.length;
      $("kpiCountSub").textContent = "No cheaper setting scores as high";
      const providers = new Map();
      for (const r of rows) {{
        if (!providers.has(r.provider)) providers.set(r.provider, []);
        providers.get(r.provider).push(r.value);
      }}
      const [provider, mean, n] = [...providers].map(([p,vals]) =>
        [p,vals.reduce((a,b)=>a+b,0)/vals.length,vals.length]).sort((a,b)=>b[1]-a[1])[0];
      $("kpiProv").innerHTML = provider;
      $("kpiProvSub").textContent = fmtScore(mean) + " across " + n + (n===1 ? " setting" : " settings");
      updateBudget();
      renderEfforts(rows);
      renderTable();
      renderPlot(rows,paretoRows,gridX,gridY,isSub);
    }}

    function fmtCost(c) {{
      return "$" + c.toLocaleString("en-US", {{ minimumFractionDigits: 2, maximumFractionDigits: c < 0.10 ? 4 : c < 1 ? 3 : 2 }});
    }}

    function costTitle(isSub) {{
      return isSub
        ? "Effective cost per task (USD, log scale)"
        : "Mean cost per task (USD, log scale)";
    }}

    function renderPlot(rows, paretoRows, gridX, gridY, isSub) {{
      const chart = document.getElementById("chart");
      if (!window.Plotly) {{
        chart.textContent = "Chart unavailable. The value ranking below includes all results.";
        chart.style.height = "auto";
        return;
      }}
      if (!chart.classList.contains("js-plotly-plot")) chart.replaceChildren();
      const traces = [
        {{
          x: gridX,
          y: gridY,
          mode: "lines",
          line: {{ color: "#1E293B", width: 2.5 }},
          name: "Value fit",
          hoverinfo: "skip",
        }},
        {{
          x: [...paretoRows.map(r => r.eff_cost), gridX.at(-1)],
          y: [...paretoRows.map(r => r.score), paretoRows.at(-1).score],
          mode: "lines",
          line: {{ color: "#0F766E", width: 1.8, shape: "hv", dash: "dash" }},
          name: `Pareto frontier (${{paretoRows.length}})`,
          hoverinfo: "skip",
        }},
      ];

      for (const pgrp of Object.keys(COLORS)) {{
        const sub = rows.filter(r => r.pgrp === pgrp);
        if (!sub.length) continue;
        traces.push({{
          x: sub.map(r => r.eff_cost),
          y: sub.map(r => r.score),
          mode: "markers",
          type: "scatter",
          name: pgrp,
          marker: {{ size: 10, symbol: "circle", color: COLORS[pgrp], line: {{ color: "#ffffff", width: 1.2 }} }},
          text: sub.map(r =>
            `<b>${{nameOf(r)}}</b><br>` +
            `Quality <b>${{fmtScore(r.score)}}</b> · ${{r.provider}}<br>` +
            `Value <b>${{fmtScore(r.value)}}</b> · Rank #${{r.rank}}<br>` +
            `Vs. fit ${{fmtSigned(r.sae)}} · API share ${{fmtShare(r)}}<br>` +
            `Cost/task <b>${{fmtCost(r.eff_cost)}}</b>` +
            (isSub ? ` (API ${{fmtCost(r.api_cost)}} / ${{r.mult.toFixed(1)}}x)` : "") +
            (r.pareto ? "<br><b>★ Pareto efficient</b>" : "")
          ),
          hoverinfo: "text",
        }});
      }}

      // Spell out sub-dollar ticks. Log-axis minor labels otherwise read "2" and "5".
      const ticks = [];
      const factors = chart.clientWidth < 520 ? [1] : [1, 2, 5];
      for (let p = Math.floor(Math.log10(gridX[0])); p <= Math.ceil(Math.log10(gridX.at(-1))); p++) {{
        for (const f of factors) ticks.push(f * 10 ** p);
      }}
      if (!ticks.some(x => x >= gridX[0] && x <= gridX.at(-1))) ticks.push(rows[0].eff_cost);
      Plotly.react("chart", traces, {{
        shapes: isSub ? [] : [{{ type: "rect", xref: "x", yref: "paper", x0: {BUDGET_LOW}, x1: {BUDGET_HIGH}, y0: 0, y1: 1, layer: "below", fillcolor: "#0f766e", opacity: .05, line: {{ width: 0 }} }}],
        xaxis: {{ type: "log", title: costTitle(isSub), gridcolor: "#e2e8f0", tickvals: ticks,
          ticktext: ticks.map(t => "$" + Number(t.toPrecision(4))) }},
        yaxis: {{ title: "Quality", gridcolor: "#e2e8f0", range: [{y_min:g}, {y_max:g}] }},
        margin: {{ l: 64, r: 24, t: 20, b: 56 }},
        legend: {{ orientation: "h", y: -0.22, x: 0, font: {{ size: 11 }} }},
        hovermode: "closest",
        paper_bgcolor: "#ffffff",
        plot_bgcolor: "#ffffff",
      }}, {{ responsive: true, displaylogo: false }});
    }}

    function effortRank(val) {{
      const key = String(val || "").toLowerCase();
      return Object.prototype.hasOwnProperty.call(EFFORT_ORDER, key) ? EFFORT_ORDER[key] : 99;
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
        case "share":
          cmp = a.share - b.share;
          break;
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
        case "value":
          cmp = a.value - b.value;
          break;
        case "sae":
          cmp = a.sae - b.sae;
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
      const reverse = document.getElementById("reverseSort");
      reverse.dataset.direction = sortDir;
      reverse.setAttribute("aria-label", sortDir === "asc" ? "Sort descending" : "Sort ascending");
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
      return (v >= 0 ? "+" : "") + v.toFixed(2);
    }}

    function phoneEntry(r) {{
      const effort = effortLabel(r.effort);
      const star = r.pareto
        ? '<svg class="pareto-star" role="img" aria-label="Pareto efficient"><use href="#paretoStar"/></svg>'
        : "";
      return `
        <details>
          <summary>
            <span class="entry-rank">${{r.rank}}</span>
            <span class="entry-model">${{r.model}}${{extraTag(r)}}${{star}}</span>
            <span class="entry-value">${{fmtScore(r.value)}}</span>
            <span class="entry-meta">
              <span><b>${{effort}}</b><i>·</i>${{fmtCost(r.eff_cost)}}</span>
              <span class="entry-score">Quality <b>${{fmtScore(r.score)}}</b></span>
            </span>
            <svg class="entry-arrow" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="m5 9 7 7 7-7"/>
            </svg>
          </summary>
          <dl>
            <dt>Vs. fit</dt><dd>${{fmtSigned(r.sae)}}</dd>
            <dt>API budget share</dt><dd>${{fmtShare(r)}}</dd>
            <dt>Released</dt><dd>${{r.released}}</dd>
            <dt>Data</dt><dd><a href="${{r.profile}}" target="_blank" rel="noopener">AA profile</a></dd>
            ${{currentMode !== "api" ? `<dt>API price</dt><dd>${{fmtCost(r.api_cost)}}</dd><dt>Multiplier</dt><dd>${{r.mult.toFixed(1)}}×</dd>` : ""}}
            <dt>Fitted score</dt><dd>${{fmtScore(r.expected)}}</dd>
            <dt>Pareto efficient</dt><dd>${{r.pareto ? "Yes" : "No"}}</dd>
            <dt>Provider</dt><dd>${{r.provider}}</dd>
          </dl>
        </details>`;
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
      meta.innerHTML = `<span>Showing </span>${{sorted.length}} of ${{currentRows.length}}<span> settings</span>`;

      document.getElementById("phoneList").innerHTML = sorted.length
        ? sorted.map(phoneEntry).join("")
        : "<p>No matching settings</p>";

      if (!sorted.length) {{
        document.getElementById("tableBody").innerHTML =
          '<tr><td colspan="10" style="text-align:center;color:var(--muted);padding:1.25rem;">No matching settings</td></tr>';
        return;
      }}

      document.getElementById("tableBody").innerHTML = sorted.map(r => {{
        const parCell = r.pareto ? '<span class="badge b-par">Yes</span>' : '<span class="muted">No</span>';
        return `
          <tr>
            <td class="num">${{r.rank}}</td>
            <td><a href="${{r.profile}}" target="_blank" rel="noopener"><b>${{r.model}}</b></a>${{extraTag(r)}}</td>
            <td>${{effortLabel(r.effort)}}</td>
            <td class="num">${{fmtCost(r.eff_cost)}}</td>
            <td class="num"><b>${{fmtScore(r.value)}}</b></td>
            <td>${{parCell}}</td>
            <td class="num">${{fmtScore(r.score)}}</td>
            <td class="num ${{r.sae >= 0 ? "pos" : "neg"}}" title="Fitted quality ${{fmtScore(r.expected)}}">${{fmtSigned(r.sae)}}</td>
            <td class="num">${{fmtShare(r)}}</td>
            <td>${{r.provider}}</td>
          </tr>
        `;
      }}).join("");
    }}

    // Wire events
    document.querySelectorAll(".mode-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".mode-btn").forEach(b => {{
          b.classList.toggle("active", b === btn);
          b.setAttribute("aria-pressed", String(b === btn));
        }});
        currentMode = btn.dataset.mode;
        if (location.protocol.startsWith("http")) {{
          const url = new URL(location.href);
          if (currentMode === "api") url.searchParams.delete("tier");
          else url.searchParams.set("tier",currentMode.slice(3));
          history.replaceState(null, "", url);
        }}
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

    $("extraPlans").addEventListener("change", recompute);
    $("budgetCap").addEventListener("input",updateBudget);
    document.querySelectorAll("[data-cap]").forEach(btn => btn.addEventListener("click", () => {{
      $("budgetCap").value = btn.dataset.cap;
      updateBudget();
    }}));
    const showMethod = () => {{ if (location.hash === "#method") $("method").open = true; }};
    window.addEventListener("hashchange", showMethod);
    document.querySelector('a[href="#method"]').addEventListener("click", () => $("method").open = true);
    showMethod();
    document.getElementById("paretoOnly").addEventListener("change", renderTable);
    document.querySelectorAll(".prov-chk").forEach(chk => chk.addEventListener("change", recompute));
    document.getElementById("searchBox").addEventListener("input", renderTable);
    const info = document.querySelector(".ranking-info");
    info.addEventListener("click", () => {{
      info.setAttribute("aria-expanded", info.getAttribute("aria-expanded") === "false" ? "true" : "false");
    }});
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
      $("extraPlans").checked = false;
      $("budgetCap").value = 100;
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

    const requestedTier = "sub" + new URLSearchParams(location.search).get("tier");
    const initialMode = Object.hasOwn(TIER_PRESETS, requestedTier) ? requestedTier : "api";
    document.querySelector('[data-mode="' + initialMode + '"]').click();
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_HTML.relative_to(ROOT)} ({len(records)} settings)")


if __name__ == "__main__":
    main()
