"""Apply the full-sample API price tradeoff to subscription pricing scenarios."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import MaxNLocator

from analyze import (
    OUTPUT_DIR,
    PROVIDER_COLORS,
    load_dataset,
    rank_settings,
    save_chart,
    write_formatted_workbook,
)

ROOT = Path(__file__).resolve().parent
SUBSIDY_PATH = ROOT / "data" / "subscription_subsidies.xlsx"
PLAN_IDS = ROOT / "data" / "plan_settings.csv"
TIERS = (20, 100, 200)


def match_subsidy(model_name: str, sub_rules: pd.DataFrame) -> pd.Series:
    matches = sub_rules[sub_rules["Model_Prefix"].apply(lambda pref: model_name.startswith(pref))]
    if matches.empty:
        raise KeyError(f"No subscription subsidy rule matched model: {model_name}")
    return matches.iloc[matches["Model_Prefix"].str.len().argmax()]


def plan_pool(api, rules, *, include_extra=False):
    """Default plans use the exact published effort list. Model-level matches are opt-in."""
    allowed = set(pd.read_csv(PLAN_IDS)["AA ID"])
    matched = api.Model.str.startswith(tuple(rules.Model_Prefix))
    primary = api["AA ID"].isin(allowed)
    if (primary & ~matched).any():
        raise ValueError("Missing subsidy for a plan setting")
    df = api.loc[matched & (primary | include_extra)].copy()
    df["Additional"] = ~df["AA ID"].isin(allowed)
    df["API_Rank"] = df.Value.rank(method="min", ascending=False).astype(int)
    return df


def fit_tier(df_sub, rules, tier):
    """Reuse the API slope even for plan costs below the fitting window."""
    df = df_sub.copy()
    if df.empty or tier not in TIERS or df["Score per Doubling"].nunique() != 1:
        raise ValueError("A valid tier and one shared API slope are required")
    df["Subsidy_Multiplier"] = [float(match_subsidy(m, rules)[f"Sub_Mult_{tier}"]) for m in df.Model]
    df["Sub_Cost"] = df.Cost / df.Subsidy_Multiplier
    ranked, fit = rank_settings(df, api_slope=df["Score per Doubling"].iloc[0])
    ranked["Rank_Shift_vs_API"] = ranked.API_Rank - ranked.Sub_Rank
    return ranked, fit


def save_tier_comparison_chart(tier_dfs: dict[str, pd.DataFrame], out_path: Path) -> None:
    """Compare the top ten settings at each monthly price."""
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, axes = plt.subplots(1, 3, figsize=(18.0, 6.4), sharey=False)
    fig.patch.set_facecolor("white")

    plan_subtitles = {
        "$20/mo": "Claude Pro / AI Pro / Plus / Muse High $15",
        "$100/mo": "Claude Max / Ultra 5x / Pro 100 / Muse Power $50",
        "$200/mo": "Claude Ultra / Ultra 20x / Pro 200 / Muse Maximum $200",
    }

    for ax, (tier_name, df_t) in zip(axes, tier_dfs.items()):
        top10 = df_t.head(10).iloc[::-1]
        y_pos = np.arange(len(top10))
        bar_cols = [PROVIDER_COLORS[p] for p in top10["Provider"]]
        vals = top10["Sub_SAE"].values
        labels = [f"{r.Model} ({r.Effort}) [{r.Subsidy_Multiplier:g}x]" for _, r in top10.iterrows()]
        bars = ax.barh(y_pos, vals, color=bar_cols, height=0.66, alpha=0.88)
        ax.bar_label(bars, labels=[f"{v:+.1f}" for v in vals], padding=4, fontsize=8.0, fontweight="bold")
        ax.axvline(0, color="#1E293B", linewidth=1.0)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, fontsize=8.1)
        pad = max(np.ptp(np.append(vals, 0)) * 0.26, 0.01)
        ax.set_xlim(min(0, vals.min()) - (pad if vals.min() < 0 else 0), max(0, vals.max()) + pad)
        ax.set_xlabel("Quality points vs. plan line", fontsize=9.6, fontweight="bold")
        ax.set_title(
            f"{tier_name}\n({plan_subtitles[tier_name]})",
            fontsize=10.0,
            fontweight="bold",
            pad=8,
        )
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.grid(True, axis="x", linestyle=":", alpha=0.55)

    handles = [
        plt.Rectangle((0, 0), 1, 1, color=col, alpha=0.9, label=prov) for prov, col in PROVIDER_COLORS.items()
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=len(handles),
        fontsize=9.5,
        frameon=True,
        bbox_to_anchor=(0.5, -0.06),
    )
    fig.suptitle(
        "Top 10 settings by subscription value • full utilization",
        fontsize=12.8,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
    ranked, _ = rank_settings(load_dataset()[0])
    df = plan_pool(ranked, rules)
    tiers = {tier: fit_tier(df, rules, tier) for tier in TIERS}
    for tier, (results, fit) in tiers.items():
        print(f"${tier}/mo • {results.Sub_Pareto.sum()} efficient • {fit.slope:.5f} points per doubling")
        print(
            results[["Sub_Rank", "Model", "Effort", "Sub_Cost", "Sub_Value", "Sub_SAE"]]
            .head(3)
            .round(4)
            .to_string(index=False)
        )

    main_tier, main_fit = tiers[100]
    comparison = main_tier[["Model", "Effort", "Provider", "Score", "Cost"]]
    for tier, (ranked, _) in tiers.items():
        fields = ranked[["Model", "Effort", "Sub_Rank", "Sub_SAE", "Sub_Pareto"]].rename(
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
        "API_Rank",
        "Rank_Shift_vs_API",
        "Score per Doubling",
        "AA ID",
        "Snapshot",
    ]
    prefixes = {match_subsidy(m, rules)["Model_Prefix"] for m in df.Model.unique()}
    write_formatted_workbook(
        OUTPUT_DIR / "subscription_model_ranking.xlsx",
        {
            "Ranking": main_tier[cols],
            "Pareto Frontier": main_tier.loc[main_tier.Sub_Pareto, cols].sort_values("Sub_Cost"),
            "Tier Comparison": comparison,
            "Ranking 20": tiers[20][0][cols],
            "Ranking 200": tiers[200][0][cols],
            "Provider Summary": providers,
            "Subsidy Multipliers": rules[rules.Model_Prefix.isin(prefixes)],
        },
    )
    save_chart(main_tier, main_fit, OUTPUT_DIR / "subscription_score_vs_cost_ranking.png", subscription=True)
    save_tier_comparison_chart(
        {f"${tier}/mo": results for tier, (results, _) in tiers.items()},
        OUTPUT_DIR / "subscription_tier_comparison.png",
    )


if __name__ == "__main__":
    main()
