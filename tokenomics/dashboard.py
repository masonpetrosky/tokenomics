"""Assemble the standalone explorer from a validated market and static assets."""

import json
import math
import re
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd

from .arena import arena_dataset
from .config import (
    DEFAULT_TIER,
    GROUP_COLORS,
    PLAN_NOTES,
    PROVIDER_COLORS,
    ROOT,
    SLIDER_MAX,
    SLIDER_MIN,
    SLIDER_STEP,
    TIERS,
)
from .frontier import BUDGET_HIGH, BUDGET_LOW, BudgetFit, fit_budget_frontier
from .ranking import rank_settings
from .snapshot import AGE_LIMIT_MONTHS
from .subscriptions import PlanAnalysis, match_subsidy
from .usage import usage_data

ASSETS = ROOT / "dashboard"
EFFORTS = ["unspecified", "non-reasoning", "minimal", "low", "medium", "high", "xhigh", "max", "persistent"]


def market_data(df: pd.DataFrame, fit: BudgetFit, analysis: PlanAnalysis) -> tuple[dict, dict]:
    """Share a slider only when provider and full tier pricing agree."""

    plans = analysis.expanded.set_index("AA ID")
    presets = {f"sub{tier}": {} for tier in TIERS}
    families = {}
    groups = {}
    aa_usage, arena_usage = usage_data(df)
    records = []
    for _, r in df.iterrows():
        model = r.Model
        family = "other"
        plan = r["AA ID"] in plans.index
        extra = plan and bool(plans.at[r["AA ID"], "Additional"])
        if plan:
            rule = match_subsidy(model, analysis.rules)
            prices = tuple(float(rule[f"Sub_Mult_{tier}"]) for tier in TIERS)
            if any(
                not SLIDER_MIN <= v <= SLIDER_MAX
                or not math.isclose(round(v / SLIDER_STEP) * SLIDER_STEP, v, abs_tol=1e-12, rel_tol=0)
                for v in prices
            ):
                raise ValueError(
                    f"Slider requires {SLIDER_MIN} to {SLIDER_MAX} in steps of {SLIDER_STEP} for {model}: {prices}"
                )
            family = groups.setdefault((r.Provider, prices), f"group_{len(groups)}")
            families.setdefault(family, set()).add(
                model + ("*" if extra and not ((plans.Model == model) & ~plans.Additional).any() else "")
            )
            for tier, multiple in zip(TIERS, prices, strict=True):
                presets[f"sub{tier}"][family] = multiple
        records.append(
            {
                "id": r["AA ID"],
                "model": model,
                "provider": r.Provider,
                "pgrp": r.PGrp,
                "family": family,
                "effort": r.Effort,
                "api_cost": r.Cost,
                "usage": aa_usage.get(r["AA ID"]),
                "score": r.Score,
                "share": r["Budget Share"],
                "released": r.Released,
                "profile": r.Profile,
                "plan": plan,
                "extra": extra,
            }
        )

    arena, date = arena_dataset(df)
    alternate = None
    if not arena.empty:
        ranked, arena_fit = rank_settings(arena)
        by_id = {r["id"]: r for r in records}
        arena_records = [
            dict(
                by_id[r["AA ID"]],
                score=r.Score,
                usage=arena_usage.get(r["AA ID"]),
                share=r["Budget Share"],
                source=r.Source,
                preliminary=bool(r.Preliminary),
            )
            for _, r in ranked.iterrows()
        ]
        alternate = dict(score_market(arena_records, arena_fit), date=date)

    return {
        **score_market(records, fit),
        "arena": alternate,
        "colors": GROUP_COLORS,
        "tiers": presets,
        "defaultTier": f"sub{DEFAULT_TIER}",
        "planNotes": {f"sub{tier}": note for tier, note in PLAN_NOTES.items()},
        "otherPlans": bool((plans.PGrp == "Other").any()),
        "efforts": {effort: i for i, effort in enumerate(EFFORTS)},
        "low": BUDGET_LOW,
        "high": BUDGET_HIGH,
    }, families


def score_market(records: list[dict], fit: BudgetFit) -> dict:
    scores = [r["score"] for r in records]
    timed = [r for r in records if r["usage"]]
    hourly = None
    if timed:
        costs = [r["usage"]["taskUSD"] * 3600 / r["usage"]["seconds"] for r in timed]
        low, high = 1.0, 100.0
        line, shares = fit_budget_frontier(costs, [r["score"] for r in timed], low, high)
        hourly = dict(low=low, high=high, slope=line.slope, intercept=line.intercept)
        for row, cost, share in zip(timed, costs, shares, strict=True):
            row.update(hourCost=cost, hourShare=float(share))
    return {
        "hourly": hourly,
        "records": records,
        "slope": float(fit.slope),
        "intercept": float(fit.intercept),
        "yMin": float(np.floor(min(scores) / 25) * 25 - 5),
        "yMax": float(np.ceil(max(scores) / 25) * 25 + 5),
    }


def write_dashboard(
    path: Path, df: pd.DataFrame, fit: BudgetFit, refs: pd.DataFrame, analysis: PlanAnalysis
) -> None:
    market, families = market_data(df, fit, analysis)
    presets = market["tiers"]
    sliders = []
    for family, models in families.items():
        multiple = presets[market["defaultTier"]][family]
        title = escape(" / ".join(sorted(models)))
        sliders.append(f"""
        <div class="slider-item">
          <label for="sl_{family}">{title} <span id="val_{family}">{multiple:.1f}x</span></label>
          <input type="range" id="sl_{family}" min="{SLIDER_MIN}" max="{SLIDER_MAX}" step="{SLIDER_STEP}" value="{multiple}" />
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

    date = pd.Timestamp(df.Snapshot.iloc[0])
    values = {
        "date": f"{date:%B} {date.day}, {date.year}",
        "count": len(df),
        "models": df.Model.nunique(),
        "months": AGE_LIMIT_MONTHS,
        "low": f"{BUDGET_LOW:.2f}",
        "high": f"{BUDGET_HIGH:g}",
        "slope": f"{fit.slope:.2f}",
        "low_cents": f"{BUDGET_LOW * 100:g}",
        "high_cents": f"{BUDGET_HIGH * 100:g}",
        "providers": provider_html,
        "extra": sum(r["extra"] for r in market["records"]),
        "sliders": slider_html,
        "weights": weights_html,
        "tiers": "\n".join(
            f'          <button class="mode-btn" data-mode="sub{tier}">${tier}/mo</button>' for tier in TIERS
        ),
        "market": json.dumps(market, allow_nan=False).replace("<", r"\u003c"),
        "css": (ASSETS / "styles.css").read_text("utf8"),
        "scripts": "\n".join(
            (ASSETS / name).read_text("utf8")
            for name in ("ranking.js", "chart.js", "table.js", "app.js", "controls.js")
        ),
    }
    template = (ASSETS / "template.html").read_text("utf8")
    html = re.sub(r"@@(\w+)@@", lambda m: str(values[m[1]]), template)
    path.write_text(html, encoding="utf8", newline="\n")
