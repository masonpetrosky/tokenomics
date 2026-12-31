"""Assemble the published workbooks and charts."""

from pathlib import Path

import pandas as pd

from .charts import save_chart, save_tier_comparison_chart
from .config import ASTRA_PARENT, DEFAULT_TIER, TIERS
from .diagnostics import reconciliation
from .frontier import BUDGET_HIGH, BUDGET_LOW, BudgetFit
from .ranking import best_value_ranges, rank_efforts
from .sensitivity import Sensitivity
from .subscriptions import PlanAnalysis, match_subsidy, parent_scenarios
from .workbooks import write_formatted_workbook


def definitions() -> pd.DataFrame:
    return pd.DataFrame(
        [
            ("Score", "Cost-weighted quality, cohort mean 100"),
            ("Briefcase", "100 + (Elo minus cohort mean) / 15"),
            ("Cost", "Mean USD per benchmark task"),
            ("Score per Doubling", "Quality penalty per price doubling"),
            ("Value", "Score minus penalty times log2(cost)"),
            ("Budget Share", "Best share of served log API budgets"),
            ("Pareto", "No strictly dominating alternative"),
            ("Sub_Cost", "API cost divided by plan multiplier"),
            ("Sub_SAE", "Score minus tier prediction"),
            ("Separate API", "No included plan allowance"),
            ("From and To", "Inclusive penalties, equal = point tie"),
            ("API_Rank", "API rank in approved subscription pool"),
            ("Tier baseline", "Mean value of tier-efficient settings"),
            ("Tie multiplier", "Astra ties best outside family"),
            ("Rank Stability", "Refitted scenarios, ties share rank"),
        ],
        columns=["Field", "Definition"],
    )


def write_api(
    output: Path,
    ranked: pd.DataFrame,
    fit: BudgetFit,
    refs: pd.DataFrame,
    snapshot: pd.DataFrame,
    stability: Sensitivity,
) -> None:
    ranking_path = output / "aa_score_vs_cost_ranking.xlsx"
    cols = [
        "Rank",
        "Model",
        "Effort",
        "Cost",
        "Score",
        "Value",
        "Score Above Expected",
        "Expected Score",
        "Pareto",
        "Budget Share",
        "Provider",
        "Released",
        "Score per Doubling",
        "Profile",
        "AA ID",
        "Snapshot",
    ]
    leaders = ranked.loc[ranked.Pareto, cols].sort_values("Cost")
    settings = rank_efforts(ranked)
    calibration = pd.DataFrame(
        [
            {
                "Snapshot": ranked.Snapshot.iloc[0],
                "Settings": len(ranked),
                "Releases": ranked.Model.nunique(),
                "Min budget USD": BUDGET_LOW,
                "Max budget USD": BUDGET_HIGH,
                "Score per Doubling": fit.slope,
                "Intercept": fit.intercept,
            }
        ]
    )
    write_formatted_workbook(
        ranking_path,
        {
            "Ranking": ranked[cols],
            "Pareto Frontier": leaders,
            "Calibration": calibration,
            "Benchmark Weights": refs,
            "Efforts": settings[["Effort Rank", *cols]],
            "Best Value Ranges": best_value_ranges(ranked),
            "Scenarios": stability.scenarios,
            "Rank Stability": stability.ranks,
            "AA Inputs": snapshot,
            "Source matches": reconciliation(ranked),
            "Definitions": definitions(),
        },
    )
    save_chart(ranked, fit, ranking_path.with_suffix(".png"))
    print(f"{len(ranked)} API settings, {len(leaders)} efficient, {fit.slope:.5f} points per doubling")
    print(ranked[cols[:7]].head().round(4).to_string(index=False))


def write_plans(output: Path, plans: PlanAnalysis) -> None:
    rules, tiers = plans.rules, plans.tiers
    for tier, (results, fit) in tiers.items():
        print(f"${tier}/mo • {results.Sub_Pareto.sum()} efficient • {fit.slope:.5f} points per doubling")
        print(
            results[["Sub_Rank", "Model", "Effort", "Sub_Cost", "Sub_Value", "Sub_SAE"]]
            .head(3)
            .round(4)
            .to_string(index=False)
        )

    main_tier, main_fit = tiers[DEFAULT_TIER]
    comparison = main_tier[["Model", "Effort", "Provider", "Score", "Cost"]]
    for tier, (tier_rows, _) in tiers.items():
        fields = tier_rows[["Model", "Effort", "Sub_Rank", "Sub_SAE", "Sub_Pareto"]].rename(
            columns={"Sub_Rank": f"Rank_{tier}", "Sub_SAE": f"SAE_{tier}", "Sub_Pareto": f"Pareto_{tier}"}
        )
        comparison = comparison.merge(fields, on=["Model", "Effort"], validate="1:1")
    providers = (
        main_tier.groupby("Provider")
        .agg(
            Configs=("Sub_SAE", "count"),
            API_Mean_SAE=("Score Above Expected", "mean"),
            Sub_Mean_SAE=("Sub_SAE", "mean"),
            Sub_Median_SAE=("Sub_SAE", "median"),
            Sub_Max_SAE=("Sub_SAE", "max"),
        )
        .sort_values("Sub_Mean_SAE", ascending=False)
        .reset_index()
    )

    cols = [
        "Sub_Rank",
        "Model",
        "Effort",
        "Sub_Cost",
        "Score",
        "Sub_Value",
        "Sub_SAE",
        "Sub_Expected_Score",
        "Sub_Pareto",
        "Provider",
        "Cost",
        "Subsidy_Multiplier",
        "Matched prefix",
        "Allowance source",
        "Billing",
        "Monthly fee USD",
        "API_Rank",
        "Rank_Shift_vs_API",
        "Score per Doubling",
        "AA ID",
        "Snapshot",
    ]
    prefixes = {match_subsidy(m, rules)["Model_Prefix"] for m in main_tier.Model.unique()}
    prefixes.add(ASTRA_PARENT)
    write_formatted_workbook(
        output / "subscription_model_ranking.xlsx",
        {
            "Ranking": main_tier[cols],
            "Pareto Frontier": main_tier.loc[main_tier.Sub_Pareto, cols].sort_values("Sub_Cost"),
            "Tier Comparison": comparison,
            **{f"Ranking {tier}": tiers[tier][0][cols] for tier in TIERS if tier != DEFAULT_TIER},
            "Provider Summary": providers,
            "Astra scenarios": parent_scenarios(plans),
            "Definitions": definitions(),
            "Subsidy Multipliers": rules[rules.Model_Prefix.isin(prefixes)],
        },
    )
    save_chart(main_tier, main_fit, output / "subscription_score_vs_cost_ranking.png", subscription=True)
    save_tier_comparison_chart(
        {f"${tier}/mo": results for tier, (results, _) in tiers.items()},
        output / "subscription_tier_comparison.png",
    )
