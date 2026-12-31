"""Refresh Markdown rankings and marked numerical summaries. Keep the surrounding analysis hand-written."""

from pathlib import Path

import pandas as pd

from .config import ROOT
from .frontier import BudgetFit
from .ranking import API, PLAN, load_dataset, rank_settings
from .sensitivity import Sensitivity, sensitivity
from .snapshot import load_snapshot
from .subscriptions import SUBSIDY_PATH, PlanAnalysis, analyze_plans, parent_scenarios
from .summaries import api_sections, plan_sections, setting


def ranking_table(ranked: pd.DataFrame, *, plan: bool) -> str:
    price = "Effective" if plan else "API"
    header = f"| Rank | Setting | {price} $/task | Quality | Value | Vs. fit |"
    divider = "| ---: | --- | ---: | ---: | ---: | ---: |"
    if not plan:
        header += " Budget share |"
        divider += " ---: |"
    rows = [header, divider]
    columns = PLAN if plan else API
    for _, record in ranked.iterrows():
        rank = str(record[columns.rank]) + (" ★" if record[columns.pareto] else "")
        residual = record[columns.residual]
        fields = [
            rank,
            setting(record),
            f"${record[columns.cost]:.4f}",
            f"{record['Score']:.2f}",
            f"{record[columns.value]:.2f}",
            f"{residual:+.2f}",
        ]
        if not plan:
            fields.append(f"{record['Budget Share']:.2%}")
        rows.append("| " + " | ".join(fields) + " |")
    return "\n".join(rows)


def replace_sections(text: str, sections: dict[str, str]) -> str:
    """Only overwrite unique, explicitly marked regions."""
    for key, body in sections.items():
        start, end = f"<!-- generated:{key} -->", f"<!-- end:{key} -->"
        if text.count(start) != 1 or text.count(end) != 1 or text.index(end) < text.index(start):
            raise ValueError(f"Expected one complete region for {key}")
        old = text[text.index(start) + len(start) : text.index(end)]
        if "<!-- generated:" in old or "<!-- end:" in old:
            raise ValueError(f"Overlapping generated regions for {key}")
        text = text[: text.index(start) + len(start)] + "\n" + body + "\n" + text[text.index(end) :]
    return text


def pricing_table(plans):
    tiers = list(plans.tiers)
    rows = [
        "| Provider | Model | " + " | ".join(f"${tier} tier" for tier in tiers) + " | Basis |",
        "| --- | --- | " + " ---: |" * len(tiers) + " --- |",
    ]
    frames = [plans.tiers[t][0].drop_duplicates("Model").set_index("Model") for t in tiers]
    for model, r in frames[0].sort_index().iterrows():
        fields = [r.Provider, model]
        for frame in frames:
            fee = frame.at[model, "Monthly fee USD"]
            mult = frame.at[model, "Subsidy_Multiplier"]
            fields.append(f"{mult:g}× (${fee:g} fee)" if pd.notna(fee) else "Separate API")
        fields.append(r["Allowance source"])
        rows.append("| " + " | ".join(str(x).replace("|", r"\|") for x in fields) + " |")
    return "\n".join(rows)


def render_reports(
    ranked: pd.DataFrame, fit: BudgetFit, refs: pd.DataFrame, plans: PlanAnalysis, stability: Sensitivity
) -> dict[Path, str]:
    api = ROOT / "README.md"
    subscriptions = ROOT / "SUBSCRIPTIONS.md"
    overview = api_sections(ranked, fit, refs)
    first = stability.ranks.iloc[0]
    total = stability.scenarios["Original leader rank"].count() - 1
    overview["stability"] = (
        f"**{setting(first)}** ranks first in **{first['Alternative wins']} of {total}** alternative "
        f"scenarios and in the top five in {first['Alternative top 5']}. Across all fitted scenarios, "
        f"its rank ranges from {first.Best} to {first.Worst}."
    )
    overview["api-ranking"] = ranking_table(ranked[ranked.Rank <= 10], plan=False)
    tiers = {tier: rows for tier, (rows, _) in plans.tiers.items()}
    sections = plan_sections(tiers, fit, int(plans.expanded.Additional.sum()))
    sections["pricing"] = pricing_table(plans)
    scenarios = parent_scenarios(plans)
    for tier, group in scenarios.groupby("Tier") if not scenarios.empty else []:
        winners = group.set_index("Scale").Winner
        sections["summary"] += (
            f"\n\nAt `${tier}`, using twice the parent Astra allowance puts **{winners[2]}** first. At three times it, **{winners[3]}** leads."
        )
    for tier, rows in tiers.items():
        sections[f"tier-{tier}"] = ranking_table(rows, plan=True)
    return {
        api: replace_sections(api.read_text("utf8"), overview),
        subscriptions: replace_sections(subscriptions.read_text("utf8"), sections),
    }


def updated_reports() -> dict[Path, str]:
    snapshot = load_snapshot()
    data, refs = load_dataset(snapshot)
    ranked, fit = rank_settings(data)
    rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
    return render_reports(ranked, fit, refs, analyze_plans(ranked, rules), sensitivity(snapshot, ranked))


if __name__ == "__main__":
    for path, report in updated_reports().items():
        path.write_text(report, encoding="utf8", newline="\n")
