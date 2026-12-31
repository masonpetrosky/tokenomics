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
    DARK_COLORS,
    DEFAULT_TIER,
    GROUP_COLORS,
    PLAN_NOTES,
    PLAN_PRODUCTS,
    PROVIDER_COLORS,
    ROOT,
    SLIDER_MAX,
    SLIDER_MIN,
    SLIDER_STEP,
    TIERS,
)
from .diagnostics import arena_checks, comparison, stress_checks
from .frontier import BUDGET_HIGH, BUDGET_LOW, HOURLY_RANGE, BudgetFit, fit_budget_frontier
from .ranking import rank_settings
from .sensitivity import Sensitivity
from .snapshot import AGE_LIMIT_MONTHS
from .subscriptions import PlanAnalysis, allowance_source, match_subsidy, monthly_fee
from .usage import usage_data

ASSETS = ROOT / "dashboard"
EFFORTS = ["unspecified", "non-reasoning", "minimal", "low", "medium", "high", "xhigh", "max", "persistent"]


def market_data(df: pd.DataFrame, fit: BudgetFit, analysis: PlanAnalysis) -> tuple[dict, dict]:
    """Share a slider only when provider and full tier pricing agree."""

    plans = analysis.expanded.set_index("AA ID")
    presets = {f"sub{tier}": {} for tier in TIERS}
    families = {}
    groups = {}
    aa_usage = usage_data()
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
            fees = tuple(monthly_fee(r.Provider, model, t) for t in TIERS)
            family = groups.setdefault((r.Provider, prices, fees), f"group_{len(groups)}")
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
                "usage": aa_usage.get((r.Model, r.Effort)),
                "score": r.Score,
                "share": r["Budget Share"],
                "released": r.Released,
                "profile": r.Profile,
                "plan": plan,
                "allowanceSource": {f"sub{tier}": allowance_source(rule.Model_Prefix, tier) for tier in TIERS}
                if plan
                else {},
                "fees": {f"sub{t}": monthly_fee(r.Provider, model, t) for t in TIERS} if plan else {},
                "extra": extra,
            }
        )

    arena, date = arena_dataset(df)
    by_id = {r["id"]: r for r in records}

    def arena_market(rows):
        if rows.empty or rows.Cost.min() >= BUDGET_HIGH:
            return None
        ranked, arena_fit = rank_settings(rows)
        arena_records = [
            dict(
                by_id[r["AA ID"]],
                score=r.Score,
                share=r["Budget Share"],
                source=r.Source,
                preliminary=bool(r.Preliminary),
                interval=arena_interval(r),
                anchorGap=round(r["Anchor gap"], 2),
            )
            for _, r in ranked.iterrows()
        ]
        market = score_market(arena_records, arena_fit)
        if rows.Source.eq("Extrapolated").any():
            market["checks"] = arena_checks(rows, arena_records)
        return dict(
            market,
            date=date,
            calibrators=rows.Calibrators.iloc[0],
            calibratorCount=int(
                (rows[rows.Source == "Measured"].groupby("Model").AAQuality.nunique() > 1).sum()
            ),
        )

    return {
        **score_market(records, fit),
        "arena": arena_market(arena),
        "measured": arena_market(arena.loc[arena.Source == "Measured"]),
        "usageDate": next(iter(aa_usage.values()))["snapshot"],
        "colors": GROUP_COLORS,
        "darkColors": DARK_COLORS,
        "tiers": presets,
        "defaultTier": f"sub{DEFAULT_TIER}",
        "planNotes": {f"sub{tier}": note for tier, note in PLAN_NOTES.items()},
        "planNames": {f"sub{tier}": names for tier, names in PLAN_PRODUCTS.items()},
        "otherPlans": bool((plans.PGrp == "Other").any()),
        "efforts": {effort: i for i, effort in enumerate(EFFORTS)},
        "low": BUDGET_LOW,
        "high": BUDGET_HIGH,
    }, families


def arena_interval(row: pd.Series) -> str:
    """Keep reported intervals distinct from sensitivity to the fitted slope."""
    if pd.notna(row["CI Low"]):
        return f"Reported CI {row['CI Low']:g}–{row['CI High']:g}"
    if pd.notna(row["Calibration low"]):
        return f"Slope check {row['Calibration low']:.1f}–{row['Calibration high']:.1f}"
    return ""


def score_market(records: list[dict], fit: BudgetFit) -> dict:
    scores = [r["score"] for r in records]
    timed = [r for r in records if r["usage"]]
    hourly = None
    horizons = []
    costs = [r["usage"]["taskUSD"] * 3600 / r["usage"]["seconds"] for r in timed]
    low, high = HOURLY_RANGE
    if costs and min(costs) < high:
        line, shares = fit_budget_frontier(costs, [r["score"] for r in timed], low, high)
        hourly = dict(low=low, high=high, slope=line.slope, intercept=line.intercept)
        quality = np.array([r["score"] for r in timed])
        last = min(c for c, q in zip(costs, quality, strict=True) if q == quality.max())
        for floor, ceiling in [(low, high), (1, 30), (0.25, 25)]:
            if min(costs) >= ceiling:
                continue
            alt, _ = fit_budget_frontier(costs, quality, floor, ceiling)
            value = quality - alt.slope * np.log2(costs)
            start = max(min(costs), floor)
            plateau = (
                math.log(ceiling / max(start, last)) / math.log(ceiling / start) if last < ceiling else 0
            )
            horizons.append(
                dict(
                    low=floor,
                    high=ceiling,
                    slope=round(alt.slope, 8),
                    last=round(last, 6),
                    plateau=round(plateau, 8),
                    winners=[timed[i]["id"] for i in np.flatnonzero(value == value.max())],
                )
            )
        task_rank = comparison(timed, [r["usage"]["taskUSD"] for r in timed], BUDGET_LOW, BUDGET_HIGH)
        hour_rank = comparison(timed, costs, low, high)
        for row, cost, share in zip(timed, costs, shares, strict=True):
            row.update(codingRank=task_rank.get(row["id"]), hourRank=hour_rank[row["id"]])
            row.update(hourCost=cost, hourShare=float(share))
    return {
        "hourly": hourly,
        "horizons": horizons,
        "records": records,
        "slope": float(fit.slope),
        "intercept": float(fit.intercept),
        "yMin": float(np.floor(min(scores) / 25) * 25 - 5),
        "yMax": float(np.ceil(max(scores) / 25) * 25 + 5),
    }


def pretty_effort(label: str) -> str:
    """Match the explorer's effort names, such as Medium and xHigh."""
    return re.sub(
        r" (non-reasoning|minimal|low|medium|high|xhigh|max)\b",
        lambda m: " xHigh" if m[1] == "xhigh" else " " + m[1].capitalize(),
        label,
    )


def long_date(date: pd.Timestamp) -> str:
    return f"{date:%B} {date.day}, {date.year}"


def stability_html(stability: Sensitivity) -> str:
    rows = []
    for scenario, winner, slope, position in stability.scenarios.iloc[:, :4].itertuples(
        index=False, name=None
    ):
        penalty = "—" if pd.isna(slope) else f"{slope:.2f}"
        rank = "—" if pd.isna(position) else f"{position:.0f}"
        rows.append(
            f"<tr><td>{escape(scenario)}</td><td>{escape(pretty_effort(winner))}</td>"
            f'<td class="num">{rank}</td><td class="num">{penalty}</td></tr>'
        )
    first = stability.ranks.iloc[0]
    effort = pretty_effort(" " + first.Effort).strip()
    count = stability.scenarios["Original leader rank"].count() - 1
    return (
        f'<p id="stabilityNote" data-wins="{first["Alternative wins"]}" data-tests="{count}">{escape(first.Model)} {escape(effort)} stays first in '
        f"{first['Alternative wins']} of {count} tests that change how we score quality or fit prices.</p>"
        '<details class="method" id="stability"><summary>How stable is the API ranking?</summary>'
        f"<p>{escape(first.Model)} {escape(effort)} ranks first in {first['Alternative wins']} of {count} "
        "alternative scenarios. Each uses the full AA task market, regardless of your filters. "
        "These counts describe sensitivity to assumptions and do not estimate win probabilities.</p>"
        "<p>Legacy Elo divides by mean rating. The 400-point scale gives rating differences 3.75 times the published influence. Equal votes average the references by release or provider. Each omission changes both quality weights and mean task cost. Equal weights change only quality. "
        "Budget scenarios change only the fitting range. Each row refits the penalty in points per cost doubling.</p>"
        '<table><thead><tr><th>Scenario</th><th>Winner</th><th class="num">Original leader rank</th>'
        '<th class="num">Penalty</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></details>"
    )


def write_dashboard(
    path: Path,
    df: pd.DataFrame,
    fit: BudgetFit,
    refs: pd.DataFrame,
    analysis: PlanAnalysis,
    stability: Sensitivity | None = None,
) -> None:
    market, families = market_data(df, fit, analysis)
    stress_checks(market, df)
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
        # The header shows the newest data. The method and hourly notes date each source.
        "date": long_date(max(date, pd.Timestamp(market["usageDate"]))),
        "aa_date": long_date(date),
        "usage_date": long_date(pd.Timestamp(market["usageDate"])),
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
        "stability": stability_html(stability) if stability else "",
        "weights": weights_html,
        "tiers": "\n".join(
            f'          <button class="mode-btn" type="button" data-mode="sub{tier}">${tier}/mo</button>'
            for tier in TIERS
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
