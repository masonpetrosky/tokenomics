"""Rank subscription plans on the API point estimates at each tier's effective costs."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analyze import (
    OUTPUT_DIR,
    compute_elo_cutoff,
    rank_settings,
    save_chart,
    write_formatted_workbook,
)
from frontier import AkaikeFrontier

ROOT = Path(__file__).resolve().parent
API_RANKING_PATH = ROOT / "outputs" / "arena_score_vs_cost_ranking.xlsx"
SUBSIDY_PATH = ROOT / "data" / "subscription_subsidies.xlsx"


def match_subsidy(model_name: str, sub_rules: pd.DataFrame) -> pd.Series:
    matches = sub_rules[sub_rules["Model_Prefix"].apply(lambda pref: model_name.startswith(pref))]
    if matches.empty:
        raise KeyError(f"No subscription subsidy rule matched model: {model_name}")
    return matches.iloc[matches["Model_Prefix"].str.len().argmax()]


TIERS = (20, 100, 200)


def fit_tier(df_sub: pd.DataFrame, rules: pd.DataFrame, tier: int) -> tuple[pd.DataFrame, AkaikeFrontier]:
    """Apply each subsidy once, then refit to this tier's efficient settings."""
    df = df_sub.copy()
    df["Subsidy_Multiplier"] = [float(match_subsidy(m, rules)[f"Sub_Mult_{tier}"]) for m in df.Model]
    df["Sub_Cost"] = df["Arena Cost"] / df.Subsidy_Multiplier
    ranked, fit = rank_settings(df, subscription=True)
    ranked["Rank_Shift_vs_API"] = ranked.API_Rank_3P - ranked.Sub_Rank
    return ranked, fit


def save_tier_comparison_chart(tier_dfs: dict[str, pd.DataFrame], out_path: Path) -> None:
    """Compare the top ten settings at each monthly price."""
    colors = {"Anthropic": "#D95F02", "Google": "#1B78D0", "OpenAI": "#1B9E77"}
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, axes = plt.subplots(1, 3, figsize=(18.0, 6.4), sharey=False)
    fig.patch.set_facecolor("white")

    plan_subtitles = {
        "$20/mo": "Claude Pro / AI Pro / Plus",
        "$100/mo": "Claude Max / Ultra 5x / Pro 100",
        "$200/mo": "Claude Ultra / Ultra 20x / Pro 200",
    }

    for ax, (tier_name, df_t) in zip(axes, tier_dfs.items()):
        top10 = df_t.head(10).iloc[::-1]
        y_pos = np.arange(len(top10))
        bar_cols = [colors[p] for p in top10["Provider"]]
        vals = top10["Sub_SAE"].values
        labels = [f"{r['Model']} ({r['Effort']}) [{r['Subsidy_Multiplier']:g}x]" for _, r in top10.iterrows()]
        ax.barh(
            y_pos,
            vals,
            color=bar_cols,
            height=0.66,
            alpha=0.88,
        )
        ax.axvline(0, color="#1E293B", linewidth=1.0)
        for i, v in enumerate(vals):
            if v >= 0:
                ax.text(
                    v + 0.8,
                    i,
                    f"+{v:.1f}",
                    va="center",
                    ha="left",
                    fontsize=8.0,
                    fontweight="bold",
                    color="#0F172A",
                )
            else:
                ax.text(
                    v - 0.8,
                    i,
                    f"{v:.1f}",
                    va="center",
                    ha="right",
                    fontsize=8.0,
                    fontweight="bold",
                    color="#0F172A",
                )
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, fontsize=8.1)
        x_lo = min(0, vals.min()) - 6
        x_hi = vals.max() * 1.18 + 4
        ax.set_xlim(x_lo, x_hi)
        ax.set_xlabel("Elo vs. fitted frontier", fontsize=9.6, fontweight="bold")
        ax.set_title(
            f"{tier_name}\n({plan_subtitles[tier_name]})",
            fontsize=10.0,
            fontweight="bold",
            pad=8,
        )
        ax.grid(True, axis="x", linestyle=":", alpha=0.55)

    handles = [plt.Rectangle((0, 0), 1, 1, color=col, alpha=0.9, label=prov) for prov, col in colors.items()]
    fig.legend(
        handles=handles, loc="lower center", ncol=3, fontsize=9.5, frameon=True, bbox_to_anchor=(0.5, -0.02)
    )
    fig.suptitle(
        "Top 10 settings by value at each subscription tier",
        fontsize=12.8,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    # The API workbook stores full precision. Only Excel number formats round for display.
    api = pd.read_excel(API_RANKING_PATH, sheet_name="Ranking")
    cutoff = compute_elo_cutoff(api["Arena Score"].to_numpy())
    df = api.loc[api.Provider.isin(["Anthropic", "OpenAI", "Google"])].copy()
    df["PGrp"] = df.Provider
    df["API_Rank_3P"] = df["Score Above Expected"].rank(method="first", ascending=False).astype(int)
    rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
    tiers = {tier: fit_tier(df, rules, tier) for tier in TIERS}
    for tier, (ranked, fit) in tiers.items():
        print(f"${tier}/mo • {ranked.Sub_Pareto.sum()} efficient settings • {fit.summary_label}")
        print(
            ranked[["Sub_Rank", "Model", "Effort", "Sub_Cost", "Sub_SAE", "Sub_Pareto"]]
            .head(5)
            .round(4)
            .to_string(index=False)
        )

    main_tier, main_fit = tiers[100]
    comparison = main_tier[
        ["Model", "Effort", "Provider", "Arena Score", "Arena Cost", "Source", "Cost Source"]
    ]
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
        "Arena Score",
        "Sub_Expected_Score",
        "Sub_SAE",
        "Sub_Pareto",
        "Source",
        "Cost Source",
        "Provider",
        "Arena Cost",
        "Subsidy_Multiplier",
        "API_Rank_3P",
        "Rank_Shift_vs_API",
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
    save_chart(
        main_tier, main_fit, OUTPUT_DIR / "subscription_score_vs_cost_ranking.png", cutoff, subscription=True
    )
    save_tier_comparison_chart(
        {f"${tier}/mo": ranked for tier, (ranked, _) in tiers.items()},
        OUTPUT_DIR / "subscription_tier_comparison.png",
    )


if __name__ == "__main__":
    main()
