"""Build the interactive explorer from the same scores and costs as the workbooks."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from analyze import (
    AGE_LIMIT_MONTHS,
    GROUP_COLORS,
    PROVIDER_COLORS,
    RESULTS_DATE,
    load_dataset,
    measured_only,
    rank_efforts,
    rank_settings,
)
from analyze_subscriptions import SUBSIDY_PATH, TIERS, match_subsidy
from arena import HLE_WEIGHT, TOKEN_WEIGHT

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
            elif values.nunique() == 1:
                cells.append('<td class="num muted">Tie</td>')
            elif values[effort] == values.max():
                cells.append(f'<td class="num"><b class="badge b-par">{values[effort]:+.1f}</b></td>')
            else:
                cells.append(f'<td class="num">{values[effort]:+.1f}</td>')
        rows.append(f'            <tr data-model="{model}"><th scope="row">{model}</th>{"".join(cells)}</tr>')
    return head, "\n".join(rows)


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    df = load_dataset()
    n_measured = len(measured_only(df))
    y_min = float(np.floor(df.Score.min() / 50) * 50 - 10)
    y_max = float(np.ceil(df.Score.max() / 50) * 50 + 10)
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
                "source": r.Source,
                "cost_source": r["Cost Source"],
                "preliminary": bool(r.Preliminary),
                "ci": [int(r["CI Low"]), int(r["CI High"])] if pd.notna(r["CI Low"]) else None,
                "hle": float(r["HLE-Diamond"]),
                "tokens": int(r["Output Tokens"]),
                "index": float(r["Effort Index"]),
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
    results_date = f"{RESULTS_DATE:%B} {RESULTS_DATE.day}, {RESULTS_DATE.year}"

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
    .source {{ font-size: .78rem; font-weight: 550; color: #475569; }}
    .source.measured {{ color: #0f766e; font-weight: 650; }}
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
        <p><a href="https://arena.ai/leaderboard/agent" target="_blank">Agent Arena Index</a> · {results_date} · {n_measured} measured settings and {n_total - n_measured} estimates across {df.Model.nunique()} models under {AGE_LIMIT_MONTHS} months old.</p>
        <p>We estimate both score and cost from the same model’s <a href="https://artificialanalysis.ai/evaluations" target="_blank">Artificial Analysis</a> results using {HLE_WEIGHT:.0%} HLE-Diamond and {TOKEN_WEIGHT:.0%} log output tokens. <a href="https://github.com/masonpetrosky/tokenomics#how-reasoning-levels-are-scaled" target="_blank">Method</a></p>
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
          <button class="mode-btn active" data-mode="api">API pricing</button>
          <button class="mode-btn" data-mode="sub20">Sub: $20/mo</button>
          <button class="mode-btn" data-mode="sub100">Sub: $100/mo</button>
          <button class="mode-btn" data-mode="sub200">Sub: $200/mo</button>
        </div>
        <div class="toggles">
{provider_html}
          <label id="otherProvWrap"><input type="checkbox" class="prov-chk" value="Other" checked /> Other</label>
          <label class="direct"><input type="checkbox" id="measuredOnly" /> Measured only</label>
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
      <p class="legend-note"><b>◆ Measured</b> by Arena &nbsp; · &nbsp; <b>● Estimated</b> from another effort &nbsp; · &nbsp; <b>†</b> Uses preliminary Arena data. The fitted line updates with provider and measurement filters.</p>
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
      <p id="rankingHelp" class="table-sub">Value is the number of Arena points above or below the fitted line at the median cost per task. Plan views divide that cost by the subsidy. A Pareto setting offers the highest score at its price with no cheaper match. Search and Pareto only preserve the ranks. Measured only refits the line using direct Arena results.</p>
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
              <th class="num sortable" data-sort="sae" tabindex="0" aria-sort="none">Value<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="pareto" tabindex="0" aria-sort="none">Pareto<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="score" tabindex="0" aria-sort="none">Arena<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="num sortable" data-sort="expected" tabindex="0" aria-sort="none">Fitted<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="source" tabindex="0" aria-sort="none">Source<span class="sort-ind" aria-hidden="true"></span></th>
              <th class="sortable" data-sort="provider" tabindex="0" aria-sort="none">Provider<span class="sort-ind" aria-hidden="true"></span></th>
            </tr>
          </thead>
          <tbody id="tableBody"></tbody>
        </table>
      </div>
    </section>

    <section class="card" id="effortPanel">
      <h3 style="margin:0;font-size:1.05rem;">Efforts within each model</h3>
      <p class="table-sub" style="margin-bottom:0;">Each row shows points above or below that model’s own line. With only one measurement, the shared formula puts all efforts on the same line, so they tie here. The overall ranking compares all models together. A dash means no data.</p>
      <div class="effort-wrap">
        <table>
          <thead><tr><th>Model</th>{effort_head}</tr></thead>
          <tbody id="effortBody">
{effort_rows}
          </tbody>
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
      source: "asc",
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

    // Every price uses this. It charges the same amount of score for each doubling of cost,
    // and it matches fit_semilog in frontier.py.
    function fitLogLine(paretoRows) {{
      const ys = paretoRows.map(r => r.score);
      if (ys.length === 1) return {{ predict: () => ys[0] }};
      const ols = olsFromFeature(paretoRows.map(r => Math.log(r.eff_cost)), ys);
      return {{ predict: c => ols.a + ols.b * Math.log(c) }};
    }}

    const measurementFilter = document.getElementById("measuredOnly");
    measurementFilter.checked = new URLSearchParams(location.search).get("measured") === "1";
    const measured = r => r.source === "Measured" && r.cost_source === "Measured";
    const origin = r => r.source + (r.preliminary ? " †" : "");
    const fmtScore = x => x.toLocaleString("en-US", {{ maximumFractionDigits: 1 }});
    function estimateBasis(r) {{
      const known = RAW_DATA.filter(a => a.model === r.model && a.source === "Measured")
        .sort((a, b) => a.index - b.index);
      const label = a => a.effort === "xhigh" ? "xHigh" : a.effort.charAt(0).toUpperCase() + a.effort.slice(1);
      if (r.source === "Interpolated") {{
        const i = known.findIndex(a => a.index >= r.index);
        const lo = known[Math.max(0, i - 1)], hi = known[Math.max(1, i)];
        if (!hi) return label(lo) + " · " + fmtScore(lo.score);
        const fraction = (r.index - lo.index) / (hi.index - lo.index);
        return `${{(100 * fraction).toFixed(1)}}% · ${{label(lo)}} → ${{label(hi)}}`;
      }}
      const a = r.index < known[0].index ? known[0] : known[known.length - 1];
      return `${{label(a)}} · ${{fmtScore(a.score)}} · ${{fmtCost(a.api_cost)}}`;
    }}
    function scoreDetail(r, sep = " · ") {{
      if (r.ci) return `95% CI ${{r.ci.map(fmtScore).join("–")}}`;
      const label = r.source === "Interpolated" ? "Share of gap" : "From";
      return `HLE-Diamond ${{r.hle.toFixed(1)}}%${{sep}}${{fmtScore(r.tokens)}} output tokens${{sep}}${{label}} ${{r.basis}}`;
    }}
    for (const r of RAW_DATA) if (r.source !== "Measured") r.basis = estimateBasis(r);

    function recompute() {{
      const activeProvs = new Set(
        Array.from(document.querySelectorAll(".prov-chk:checked")).map(c => c.value)
      );
      const isSub = currentMode.startsWith("sub");
      document.getElementById("otherProvWrap").classList.toggle("hidden", isSub || !RAW_DATA.some(r => r.pgrp === "Other"));
      const subs = getSliderSubs();
      let rows = RAW_DATA.filter(r => {{
        if (!activeProvs.has(r.pgrp)) return false;
        if (measurementFilter.checked && !measured(r)) return false;
        if (isSub && r.pgrp === "Other") return false;
        return true;
      }}).map(r => {{
        const mult = isSub ? subs[r.family] : 1;
        return {{ ...r, eff_cost: r.api_cost / mult, mult }};
      }});

      // No model in this snapshot has the three measured efforts needed for a fit.
      document.getElementById("effortPanel").classList.toggle("hidden", measurementFilter.checked || !rows.length);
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
        if (window.Plotly) Plotly.newPlot("chart", [], {{
          xaxis: {{ type: "log", title: costTitle(isSub), gridcolor: "#e2e8f0", tickprefix: "$" }},
          yaxis: {{ title: "Agent Arena Index", gridcolor: "#e2e8f0", range: [{y_min:g}, {y_max:g}] }},
          margin: {{ l: 64, r: 24, t: 20, b: 56 }},
          paper_bgcolor: "#ffffff",
          plot_bgcolor: "#ffffff",
        }}, {{ responsive: true, displaylogo: false }});
        renderTable();
        return;
      }}

      // Only the efficient set determines the fitted line, including in filtered views.
      rows.forEach(r => {{
        r.pareto = !rows.some(t =>
          (t.eff_cost < r.eff_cost && t.score >= r.score) ||
          (t.eff_cost === r.eff_cost && t.score > r.score)
        );
      }});
      const efficient = rows.filter(r => r.pareto).sort((a, b) => a.eff_cost - b.eff_cost);
      const paretoRows = efficient.filter((r, i) => !i || r.eff_cost !== efficient[i-1].eff_cost);
      const fit = fitLogLine(paretoRows);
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
        document.getElementById("kpiTopSub").textContent = `${{fmtSigned(top.sae)}} points · ${{fmtCost(top.eff_cost)}} · ${{origin(top)}}`;
        const best = paretoRows[paretoRows.length - 1];
        document.getElementById("kpiScore").textContent = fmtScore(best.score);
        document.getElementById("kpiScoreSub").textContent = `${{best.model}} (${{best.effort}}) · ${{fmtCost(best.eff_cost)}} · ${{origin(best)}}`;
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
        document.getElementById("kpiProvSub").textContent = `Mean ${{fmtSigned(provBest[1])}} vs. fitted line`;
      }}

      renderPlot(rows, paretoRows, gridX, gridY, isSub);
      renderTable();
    }}

    function fmtCost(c) {{
      return "$" + c.toLocaleString("en-US", {{ minimumFractionDigits: 2, maximumFractionDigits: c < 0.10 ? 4 : c < 1 ? 3 : 2 }});
    }}

    function costTitle(isSub) {{
      return isSub
        ? "Effective cost per task (USD, log scale)"
        : "Median cost per task (USD, log scale)";
    }}

    function renderPlot(rows, paretoRows, gridX, gridY, isSub) {{
      const chart = document.getElementById("chart");
      if (!window.Plotly) {{
        chart.textContent = "Chart unavailable. The value ranking below includes all results.";
        chart.style.height = "auto";
        return;
      }}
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
          marker: {{ size: 10, symbol: sub.map(r => measured(r) ? "diamond" : "circle"), color: COLORS[pgrp], line: {{ color: "#ffffff", width: 1.2 }} }},
          text: sub.map(r =>
            `<b>${{r.model}} (${{r.effort}})</b><br>` +
            `Arena <b>${{fmtScore(r.score)}}</b> · ${{origin(r)}}<br>` +
            scoreDetail(r, "<br>") + "<br>" +
            `Value: <b>${{fmtSigned(r.sae)}}</b> • Rank #${{r.rank}}<br>` +
            `Cost/task: <b>${{fmtCost(r.eff_cost)}}</b>` +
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
      Plotly.newPlot("chart", traces, {{
        xaxis: {{ type: "log", title: costTitle(isSub), gridcolor: "#e2e8f0", tickvals: ticks,
          ticktext: ticks.map(t => "$" + Number(t.toPrecision(4))) }},
        yaxis: {{ title: "Agent Arena Index", gridcolor: "#e2e8f0", range: [{y_min:g}, {y_max:g}] }},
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
        case "source":
          cmp = a.source.localeCompare(b.source);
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
      return (v >= 0 ? "+" : "") + v.toFixed(1);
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
              <span class="entry-score">Arena${{measured(r) ? "" : " est."}} <b>${{fmtScore(r.score)}}${{r.preliminary ? "†" : ""}}</b></span>
            </span>
            <svg class="entry-arrow" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="m5 9 7 7 7-7"/>
            </svg>
          </summary>
          <dl>
            <dt>Arena source</dt><dd>${{origin(r)}}</dd>
            ${{r.ci ? `<dt>95% interval</dt><dd>${{r.ci.map(fmtScore).join("–")}}</dd>` : ""}}
            <dt>API cost source</dt><dd>${{r.cost_source}}</dd>
            <dt>HLE-Diamond</dt><dd>${{r.hle.toFixed(1)}}%</dd>
            <dt>AA output tokens</dt><dd>${{fmtScore(r.tokens)}}</dd>
            ${{r.basis ? `<dt>${{r.source === "Interpolated" ? "Share of gap" : "Measured at"}}</dt><dd>${{r.basis}}</dd>` : ""}}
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
            <td><b>${{r.model}}</b></td>
            <td>${{r.effort}}</td>
            <td class="num">${{fmtCost(r.eff_cost)}}</td>
            <td class="num ${{r.sae >= 0 ? "pos" : "neg"}}">${{fmtSigned(r.sae)}}</td>
            <td>${{parCell}}</td>
            <td class="num">${{fmtScore(r.score)}}</td>
            <td class="num">${{fmtScore(r.expected)}}</td>
            <td class="source ${{measured(r) ? "measured" : ""}}" title="API cost · ${{r.cost_source}} · ${{scoreDetail(r)}}">${{origin(r)}}</td>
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

    function updateMeasurementFilter() {{
      if (location.protocol.startsWith("http")) {{
        const url = new URL(location.href);
        if (measurementFilter.checked) url.searchParams.set("measured", "1");
        else url.searchParams.delete("measured");
        history.replaceState(null, "", url);
      }}
      recompute();
    }}
    measurementFilter.addEventListener("change", updateMeasurementFilter);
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
      measurementFilter.checked = false;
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
      updateMeasurementFilter();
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
