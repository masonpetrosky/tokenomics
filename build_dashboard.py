"""Build the interactive explorer from the same scores and costs as the workbooks."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from analyze import (
    GROUP_COLORS,
    PROVIDER_COLORS,
    load_benchmarks,
    load_dataset,
    rank_efforts,
    rank_settings,
)
from analyze_subscriptions import SUBSIDY_PATH, TIERS, match_subsidy

ROOT = Path(__file__).resolve().parent
OUT_HTML = ROOT / "docs" / "index.html"
EFFORTS = ["none given", "non-reasoning", "low", "medium", "high", "xhigh", "max", "persistent"]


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


def effort_table(df: pd.DataFrame) -> tuple[str, str]:
    """Return header cells and rows comparing each model's efforts on its own line."""
    efforts = rank_efforts(rank_settings(df)[0])
    columns = sorted(efforts.Effort.unique(), key=EFFORTS.index)
    head = "".join(f'<th class="num">{"xHigh" if e == "xhigh" else e.capitalize()}</th>' for e in columns)
    rows = []
    for model, group in efforts.groupby("Model", sort=False):
        values = group.set_index("Effort")["Score Above Expected"]
        cells = []
        for effort in columns:
            if effort not in values:
                cells.append('<td class="num muted">—</td>')
            elif effort == group.Effort.iloc[0]:
                cells.append(f'<td class="num"><b class="badge b-par">{values[effort]:+.3f}</b></td>')
            else:
                cells.append(f'<td class="num">{values[effort]:+.3f}</td>')
        rows.append(f'            <tr data-model="{model}"><th scope="row">{model}</th>{"".join(cells)}</tr>')
    return head, "\n".join(rows)


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    df = load_dataset()
    n_benchmarks = load_benchmarks()[0].shape[1]
    y_min = min(0.0, float(np.floor(df["Score"].min() * 10) / 10))
    y_max = float(np.ceil(df["Score"].max() * 10) / 10) + 0.05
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
                "pgrp": str(r["PGrp"]),
                "family": family,
                "effort": str(r["Effort"]),
                "api_cost": float(r["Cost"]),
                "score": float(r["Score"]),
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
    provider_html = "\n".join(
        f'          <label><input type="checkbox" class="prov-chk" value="{p}" checked /> {p}</label>'
        for p in PROVIDER_COLORS
    )
    effort_head, effort_rows = effort_table(df)
    data_json = json.dumps(records, allow_nan=False)
    tier_json = json.dumps(presets, allow_nan=False)
    n_total = len(records)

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
      .effort-wrap tr {{ display: grid; grid-template-columns: repeat({effort_head.count("<th")}, 1fr); }}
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
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <div>
        <h1>Tokenomics · Model value explorer</h1>
        <p>{n_total} settings scored on {n_benchmarks} <a href="https://artificialanalysis.ai/evaluations" target="_blank">Artificial Analysis</a> benchmarks. A score of 1.0 is the average setting. Benchmarks that cost more to run carry more weight, so scores differ from the Artificial Analysis Intelligence Index.</p>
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
{provider_html}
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
        <div class="k-label">Highest score</div>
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
      <h3 style="margin:0;font-size:1.05rem;">Best effort for each model</h3>
      <p class="table-sub" style="margin-bottom:0;">If you’ve already picked a model, this shows which effort gives the best score for its cost. Each row fits a line to that model’s settings alone and shows how far each score sits above or below it, with the best highlighted. Compare numbers within a row, not between models. The value ranking below compares all models at once, so it can favor a different effort. Subscription prices don’t change these numbers, because a plan’s subsidy applies to all of a model’s efforts equally.</p>
      <div class="effort-wrap">
        <table>
          <thead><tr><th>Model</th>{effort_head}</tr></thead>
          <tbody id="effortBody">
{effort_rows}
          </tbody>
        </table>
      </div>
    </section>

    <section class="card ranking-panel">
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
      <p id="rankingHelp" class="table-sub">Cost is the total to run every benchmark once, divided by the plan’s subsidy in the subscription views. Value is the score minus the fitted score at that cost. A setting is Pareto efficient if no alternative costs less for equal or better quality, or scores higher for the same price. Search and the Pareto filter keep the original ranks.</p>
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
              <th class="num sortable" data-sort="eff_cost" tabindex="0" aria-sort="none">Cost<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="sae" tabindex="0" aria-sort="none">Value<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="pareto" tabindex="0" aria-sort="none">Pareto<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="score" tabindex="0" aria-sort="none">Score<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="expected" tabindex="0" aria-sort="none">Fitted Score<span class="sort-ind" aria-hidden="true"></span></th>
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
    const COLORS = {json.dumps(GROUP_COLORS)};
    const TIER_PRESETS = {tier_json};
    const SLIDER_KEYS = Object.keys(TIER_PRESETS.sub100);

    const EFFORT_ORDER = {json.dumps({effort: i for i, effort in enumerate(EFFORTS)})};
    const DEFAULT_SORT_DIR = {{
      rank: "asc",
      model: "asc",
      provider: "asc",
      effort: "desc",
      eff_cost: "asc",
      score: "desc",
      expected: "desc",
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

    // API prices use this alone. It matches fit_semilog in frontier.py.
    function fitLogLine(paretoRows) {{
      const ys = paretoRows.map(r => r.score);
      if (ys.length === 1) return {{ predict: () => ys[0] }};
      const ols = olsFromFeature(paretoRows.map(r => Math.log(r.eff_cost)), ys);
      return {{
        aicc: aiccGauss(ols.rss, ys.length, 2),
        predict: c => ols.a + ols.b * Math.log(c),
      }};
    }}

    // Subscription prices use this average.
    function fitAkaikeFrontier(paretoRows) {{
      // Akaike-weighted (AICc) convex combination of strictly increasing families
      // (matching frontier.py): Semi-Log (k=2), Box-Cox Power Law (k=3, p in [0.0, 0.25]),
      // Shifted Log (k=3), S-curve in log cost with a floor and a ceiling (k=4)
      const xs = paretoRows.map(r => r.eff_cost);
      const lxs = xs.map(x => Math.log(x));
      const ys = paretoRows.map(r => r.score);
      const n = ys.length;

      const semiCand = fitLogLine(paretoRows);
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

      const sCurve = (mid, slope) => {{
        const shape = lc => 1 / (1 + Math.exp(-slope * (lc - mid)));
        const ols = olsFromFeature(lxs.map(shape), ys);
        return {{ rss: ols.rss, predict: c => ols.a + ols.b * shape(Math.log(c)) }};
      }};
      const midLo = Math.min(...lxs) - 3, midHi = Math.max(...lxs) + 3;
      const bestMid = slope => minimize1D(mid => sCurve(mid, slope).rss, midLo, midHi, 60);
      const slopeOpt = minimize1D(slope => sCurve(bestMid(slope), slope).rss, 0.3, 6.0, 60);
      const scFit = sCurve(bestMid(slopeOpt), slopeOpt);
      const scCand = {{ aicc: aiccGauss(scFit.rss, n, 4), predict: scFit.predict }};

      const cands = [semiCand, bcCand, shCand, scCand];
      const finite = cands.map(c => c.aicc).filter(v => Number.isFinite(v));
      const minA = finite.length ? Math.min(...finite) : 0;
      const rawW = cands.map(c => Number.isFinite(c.aicc) ? Math.exp(-0.5 * Math.min(c.aicc - minA, 500)) : 0);
      const sumW = rawW.reduce((a, b) => a + b, 0) || 1;
      const parts = cands.map((c, i) => [rawW[i] / sumW, c.predict]).filter(([w]) => w > 0);

      const predict = c => parts.reduce((sum, [w, f]) => sum + w * f(c), 0);
      return {{ predict }};
    }}

    function recompute() {{
      const activeProvs = new Set(
        Array.from(document.querySelectorAll(".prov-chk:checked")).map(c => c.value)
      );
      const isSub = currentMode.startsWith("sub");
      document.getElementById("otherProvWrap").classList.toggle("hidden", isSub || !RAW_DATA.some(r => r.pgrp === "Other"));
      const subs = getSliderSubs();
      let rows = RAW_DATA.filter(r => {{
        if (!activeProvs.has(r.pgrp)) return false;
        if (isSub && r.pgrp === "Other") return false;
        return true;
      }}).map(r => {{
        const mult = isSub ? subs[r.family] : 1;
        return {{ ...r, eff_cost: r.api_cost / mult, mult }};
      }});

      const shownModels = new Set(rows.map(r => r.model));
      document.querySelectorAll("#effortBody tr").forEach(tr => {{
        tr.classList.toggle("hidden", !shownModels.has(tr.dataset.model));
      }});

      if (rows.length === 0) {{
        currentRows = [];
        document.getElementById("kpiTopModel").textContent = "—";
        document.getElementById("kpiTopSub").textContent = "Select at least one provider";
        document.getElementById("kpiScore").textContent = "—";
        document.getElementById("kpiScoreSub").textContent = "No settings displayed";
        document.getElementById("kpiPareto").textContent = "—";
        document.getElementById("kpiCountSub").textContent = "—";
        document.getElementById("kpiProv").textContent = "—";
        document.getElementById("kpiProvSub").textContent = "—";
        Plotly.newPlot("chart", [], {{
          xaxis: {{ type: "log", title: costTitle(isSub), gridcolor: "#e2e8f0", tickprefix: "$" }},
          yaxis: {{ title: "Score (1.0 = average setting)", gridcolor: "#e2e8f0", range: [{y_min:g}, {y_max:g}] }},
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
      const fit = isSub ? fitAkaikeFrontier(paretoRows) : fitLogLine(paretoRows);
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
        document.getElementById("kpiTopSub").textContent = `${{fmtSigned(top.sae)}} vs. fitted curve • ${{fmtCost(top.eff_cost)}}`;
        const best = paretoRows[paretoRows.length - 1];
        document.getElementById("kpiScore").textContent = best.score.toFixed(3);
        document.getElementById("kpiScoreSub").textContent = `${{best.model}} (${{best.effort}}) • ${{fmtCost(best.eff_cost)}}`;
        document.getElementById("kpiPareto").textContent = `${{efficient.length}} of ${{rows.length}}`;
        document.getElementById("kpiCountSub").textContent = "No cheaper setting scores as high";

        const provMap = {{}};
        rows.forEach(r => {{
          if (!provMap[r.pgrp]) provMap[r.pgrp] = [];
          provMap[r.pgrp].push(r.sae);
        }});
        const provBest = Object.entries(provMap)
          .map(([p, arr]) => [p, arr.reduce((a, b) => a + b, 0) / arr.length])
          .sort((a, b) => b[1] - a[1])[0];
        document.getElementById("kpiProv").textContent = provBest[0];
        document.getElementById("kpiProvSub").textContent = `Mean ${{fmtSigned(provBest[1])}} vs. fitted curve`;
      }}

      renderPlot(rows, paretoRows, gridX, gridY, isSub);
      renderTable();
    }}

    function fmtCost(c) {{
      return "$" + c.toLocaleString("en-US", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
    }}

    function costTitle(isSub) {{
      return isSub
        ? "Effective cost to run every benchmark (USD, log scale)"
        : "Cost to run every benchmark (USD, log scale)";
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

      for (const pgrp of Object.keys(COLORS)) {{
        const sub = rows.filter(r => r.pgrp === pgrp);
        if (!sub.length) continue;
        traces.push({{
          x: sub.map(r => r.eff_cost),
          y: sub.map(r => r.score),
          mode: "markers",
          type: "scatter",
          name: pgrp,
          marker: {{ size: 10, color: COLORS[pgrp], line: {{ color: "#ffffff", width: 1.2 }} }},
          text: sub.map(r =>
            `<b>${{r.model}} (${{r.effort}})</b><br>` +
            `Score: <b>${{r.score.toFixed(3)}}</b> (fitted ${{r.expected.toFixed(3)}})<br>` +
            `Value: <b>${{fmtSigned(r.sae)}}</b> • Rank #${{r.rank}}<br>` +
            `Cost: <b>${{fmtCost(r.eff_cost)}}</b>` +
            (isSub ? ` (API ${{fmtCost(r.api_cost)}} / ${{r.mult.toFixed(1)}}x)` : "") +
            (r.pareto ? "<br><b>★ Pareto efficient</b>" : "")
          ),
          hoverinfo: "text",
        }});
      }}

      Plotly.newPlot("chart", traces, {{
        xaxis: {{ type: "log", title: costTitle(isSub), gridcolor: "#e2e8f0", tickprefix: "$" }},
        yaxis: {{ title: "Score (1.0 = average setting)", gridcolor: "#e2e8f0", range: [{y_min:g}, {y_max:g}] }},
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
      return (v >= 0 ? "+" : "") + v.toFixed(3);
    }}

    function phoneEntry(r) {{
      const effort = r.effort === "xhigh" ? "xHigh" : r.effort.charAt(0).toUpperCase() + r.effort.slice(1);
      const star = r.pareto
        ? '<svg class="pareto-star" role="img" aria-label="Pareto efficient"><use href="#paretoStar"/></svg>'
        : "";
      return `
        <details>
          <summary>
            <span class="entry-rank">${{r.rank}}</span>
            <span class="entry-model">${{r.model}}${{star}}</span>
            <span class="entry-value ${{r.sae >= 0 ? "pos" : "neg"}}">${{fmtSigned(r.sae)}}</span>
            <span class="entry-meta">
              <span><b>${{effort}}</b><i>·</i>${{fmtCost(r.eff_cost)}}</span>
              <span class="entry-score">Score <b>${{r.score.toFixed(3)}}</b></span>
            </span>
            <svg class="entry-arrow" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="m5 9 7 7 7-7"/>
            </svg>
          </summary>
          <dl>
            <dt>Fitted score</dt><dd>${{r.expected.toFixed(3)}}</dd>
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
          '<tr><td colspan="9" style="text-align:center;color:var(--muted);padding:1.25rem;">No matching settings</td></tr>';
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
            <td class="num">${{r.score.toFixed(3)}}</td>
            <td class="num">${{r.expected.toFixed(3)}}</td>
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
