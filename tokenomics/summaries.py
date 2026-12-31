"""Snapshot-specific figures for the two public reports."""

import pandas as pd

from .config import DEFAULT_TIER
from .frontier import BUDGET_HIGH, BUDGET_LOW, BudgetFit, fit_budget_frontier
from .ranking import best_value_ranges
from .snapshot import AGE_LIMIT_MONTHS


def setting(row: pd.Series) -> str:
    effort = "xHigh" if row.Effort == "xhigh" else row.Effort.capitalize()
    return f"{row.Model} {effort}".replace("|", r"\|")


def date_label(day: pd.Timestamp) -> str:
    return f"{day:%B} {day.day}, {day.year}"


def interpretation(api: pd.DataFrame, fit: BudgetFit) -> str:
    leader = api.iloc[0]
    lines = [
        (
            f"- **Value** = quality − {fit.slope:.5f} × log₂(price in dollars). Doubling the price "
            f"costs {fit.slope:.2f} points. At `$1` the value equals the quality."
        ),
        (
            f"- **Vs. fit** = value − {fit.intercept:.5f} in the API view. This is the quality "
            "margin over the line at the setting’s price. Both columns give the same ordering "
            "within a view."
        ),
        (
            "- **★ Pareto efficient** means no cheaper option scores as high and no option at the "
            "same price scores higher. Changing providers updates visible ranks and efficiency "
            "while preserving the full API fit. Search and Pareto-only filtering preserve those "
            "ranks."
        ),
    ]
    ranges = best_value_ranges(api)
    interval = ranges[(ranges.Model == leader.Model) & (ranges.Effort == leader.Effort)]
    note = "- **Sensitivity** depends on the penalty per doubling."
    if not interval.empty:
        row = interval.iloc[0]
        bound = (
            f"between {row.From:.2f} and {row.To:.2f}" if row.To < float("inf") else f"above {row.From:.2f}"
        )
        if row.From == row.To:
            note += f" {setting(leader)} ties for first only at {row.From:.2f}."
        else:
            note += f" {setting(leader)} leads for penalties {bound}."
    high = BUDGET_HIGH / 2
    if max(BUDGET_LOW, api.Cost.min()) < high:
        alternative, _ = fit_budget_frontier(api.Cost, api.Score, high=high)
        winner = api.loc[(api.Score - alternative.predict(api.Cost)).idxmax()]
        note += (
            f" Lowering the ceiling to `${high:g}` gives {alternative.slope:.2f} points per "
            f"doubling and puts {setting(winner)} first."
        )
    lines.append(note + " The workbook includes the switching points.")
    return "\n".join(lines)


def api_sections(api: pd.DataFrame, fit: BudgetFit, refs: pd.DataFrame) -> dict[str, str]:
    day = pd.Timestamp(api.Snapshot.iloc[0])
    start = day - pd.DateOffset(months=AGE_LIMIT_MONTHS)
    leader = api.iloc[0]
    best = api.sort_values(["Score", "Cost"], ascending=[False, True]).iloc[0]
    overview = (
        f"**{setting(leader)}** leads the {date_label(day)} API ranking with "
        f"**{leader.Score:.2f} quality** at **`${leader.Cost:.4f}` per task**."
    )
    if (api.Rank == 1).sum() > 1:
        names = " / ".join(setting(r) for _, r in api[api.Rank == 1].iterrows())
        overview = (
            f"**{names}** share first place in the {date_label(day)} API ranking at {leader.Value:.2f} value."
        )
    elif len(api) > 1:
        second = api.iloc[1]
        overview += (
            f" Its value of {leader.Value:.2f} is {leader.Value - second.Value:.2f} points ahead of "
            f"{setting(second)}."
        )
    overview += f" {setting(best)} has the highest quality at {best.Score:.2f} for `${best.Cost:.4f}`."
    overview += (
        "\n\nThe [explorer](https://masonpetrosky.github.io/tokenomics/#ranking) covers "
        f"{len(api)} settings from {api.Model.nunique()} releases. All have results on "
        f"{len(refs)} [Artificial Analysis "
        "benchmarks](https://artificialanalysis.ai/evaluations). Each setting combines a model "
        "release with a reasoning effort. Unspecified effort indicates that the profile "
        "supplies no effort label."
    )
    weights = ["| Benchmark | Mean result | Mean $/task | Weight |", "| --- | ---: | ---: | ---: |"]
    for _, r in refs.sort_values("Weight", ascending=False).iterrows():
        weights.append(
            f"| {r.Benchmark} | {r['Average Score']:,.2f} | ${r['Average Cost']:.4f} | {r.Weight:.2%} |"
        )
    most = api.loc[api["Budget Share"].idxmax()]
    return {
        "overview": overview,
        "window": (
            f"We use non-deprecated settings released after {date_label(start)} and "
            f"through {date_label(day)}. Each needs complete results and a positive cost per task "
            f"on every benchmark. The {AGE_LIMIT_MONTHS}-month window moves with each new snapshot. "
            "Score and price come directly from the same effort’s benchmark data."
        ),
        "weights": "\n".join(weights),
        "budget": (
            f"At every budget between **`${BUDGET_LOW:.2f}` and `${BUDGET_HIGH:g}` per "
            "task**, find the highest affordable quality. Fit a line to that staircase using log₂ "
            "of the budget. Each doubling gets the same weight. The limits are a modeling choice "
            "and are independent of the most expensive efficient model. Unserved budgets below the "
            "cheapest setting are skipped. We rank every setting, including "
            f"{sum(api.Cost < BUDGET_LOW)} below the floor and {sum(api.Cost > BUDGET_HIGH)} above "
            "the ceiling."
        ),
        "example": (
            f"{setting(most)} has the largest budget share at "
            f"{most['Budget Share']:.2%}. Across the market, "
            f"{sum(api.Pareto & (api['Budget Share'] == 0))} efficient settings receive zero share "
            "because their intervals fall outside the fitting range."
        ),
        "interpretation": interpretation(api, fit),
    }


def plan_sections(tiers: dict[int, pd.DataFrame], fit: BudgetFit, extra: int) -> dict[str, str]:
    main = tiers[DEFAULT_TIER]
    date = date_label(pd.Timestamp(main.Snapshot.iloc[0]))
    summary = [
        f"**{date}.** Each tier compares the same {len(main)} model and effort pairs.",
        "",
        "| Tier | Best value | Effective $/task | Quality | Value | Lead | Efficient |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for tier, rows in tiers.items():
        r = rows.iloc[0]
        lead = f"{r.Sub_Value - rows.iloc[1].Sub_Value:.2f}" if len(rows) > 1 else "—"
        names = " / ".join(setting(row) for _, row in rows[rows.Sub_Rank == 1].iterrows())
        price, score = f"${r.Sub_Cost:.4f}", f"{r.Score:.2f}"
        if (rows.Sub_Rank == 1).sum() > 1:
            lead = "Tie"
            price = score = "—"
        summary.append(
            (
                f"| [${tier}/mo](https://masonpetrosky.github.io/tokenomics/?tier={tier}#ranking) | "
                f"{names} | {price} | {score} | {r.Sub_Value:.2f} | {lead} | "
                f"{rows.Sub_Pareto.sum()} |"
            )
        )
    return {
        "summary": "\n".join(summary),
        "primary": f"## Results at ${DEFAULT_TIER} per month",
        "comparison": (
            f"All tiers use the same quality scores and **{fit.slope:.5f} points per "
            "cost doubling** as the full API ranking, even when plan costs fall below the API fit "
            "range. Value subtracts that penalty times log₂ of effective dollars per task. In each "
            "plan, “Vs. fit” subtracts the average value of that tier’s Pareto settings. ★ marks "
            f"Pareto efficiency at plan prices. Rank shifts compare the same {len(main)} settings "
            "at API and plan prices.\n\nThe [default list](data/plan_settings.csv) matches exact "
            f"AA setting IDs. The explorer offers {extra} additional model-level estimates marked "
            "with an asterisk. Their individual efforts have unverified access. They are excluded "
            "from the figures, workbook and tables here."
        ),
    }
