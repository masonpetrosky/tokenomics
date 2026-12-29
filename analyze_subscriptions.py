"""Rank the same scores at each subscription tier's effective costs."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import MaxNLocator

from analyze import (
    API_RANKING_PATH,
    OUTPUT_DIR,
    PROVIDER_COLORS,
    best_value_ranges,
    rank_settings,
    save_chart,
    unseen_model_error,
    write_formatted_workbook,
)
from frontier import FrontierFit, fit_akaike_frontier, fit_saturating, fit_semilog

ROOT = Path(__file__).resolve().parent
SUBSIDY_PATH = ROOT / "data" / "subscription_subsidies.xlsx"


def match_subsidy(model_name: str, sub_rules: pd.DataFrame) -> pd.Series:
    matches = sub_rules[sub_rules["Model_Prefix"].apply(lambda pref: model_name.startswith(pref))]
    if matches.empty:
        raise KeyError(f"No subscription subsidy rule matched model: {model_name}")
    return matches.iloc[matches["Model_Prefix"].str.len().argmax()]


TIERS = (20, 100, 200)


def fit_tier(df_sub: pd.DataFrame, rules: pd.DataFrame, tier: int) -> tuple[pd.DataFrame, FrontierFit]:
    """Apply each subsidy once, then refit to this tier's efficient settings."""
    df = df_sub.copy()
    df["Subsidy_Multiplier"] = [float(match_subsidy(m, rules)[f"Sub_Mult_{tier}"]) for m in df.Model]
    df["Sub_Cost"] = df["Cost"] / df.Subsidy_Multiplier
    ranked, fit = rank_settings(df, subscription=True)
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
        labels = [
            f"{r.Model} ({r.Effort}) [{r.Subsidy_Multiplier:g}x]" + (" ◆" if r.Source == "Measured" else "")
            for _, r in top10.iterrows()
        ]
        bars = ax.barh(y_pos, vals, color=bar_cols, height=0.66, alpha=0.88)
        ax.bar_label(bars, labels=[f"{v:+.1f}" for v in vals], padding=4, fontsize=8.0, fontweight="bold")
        ax.axvline(0, color="#1E293B", linewidth=1.0)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, fontsize=8.1)
        pad = max(np.ptp(np.append(vals, 0)) * 0.26, 0.01)
        ax.set_xlim(min(0, vals.min()) - (pad if vals.min() < 0 else 0), max(0, vals.max()) + pad)
        ax.set_xlabel("Arena points vs. fitted frontier", fontsize=9.6, fontweight="bold")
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
        "Top 10 settings by subscription value   •   ◆ Measured by Arena",
        fontsize=12.8,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def load_api(sheet: str) -> pd.DataFrame:
    """Keep the API comparison in the same population as the subscription ranking."""
    api = pd.read_excel(API_RANKING_PATH, sheet_name=sheet)
    df = api.loc[api.Provider.isin(PROVIDER_COLORS)].copy()
    df["PGrp"] = df.Provider
    df["API_Rank"] = df["Score Above Expected"].rank(method="first", ascending=False).astype(int)
    return df


def main() -> None:
    df = load_api("Ranking")
    measured = load_api("Measured Only")
    rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
    tiers = {tier: fit_tier(df, rules, tier) for tier in TIERS}
    direct = {tier: fit_tier(measured, rules, tier)[0] for tier in TIERS}
    for tier, (ranked, fit) in tiers.items():
        print(f"${tier}/mo • {ranked.Sub_Pareto.sum()} efficient settings • {fit.name}: {fit.equation}")
        used, levelling, average = (
            unseen_model_error(ranked, curve, subscription=True)
            for curve in (fit_semilog, fit_saturating, fit_akaike_frontier)
        )
        print(
            f"Typical miss: {fit.rmse:.4f} on fitted settings, {used:.4f} on unseen models "
            f"(unseen: Saturating {levelling:.4f}, average of four curves {average:.4f})"
        )
        print(
            f"The line charges {fit.params[1] * np.log(2):.3f} for each doubling of cost. Best value by charge:"
        )
        print(best_value_ranges(ranked, subscription=True).round(3).to_string(index=False))
        print(
            ranked[["Sub_Rank", "Model", "Effort", "Sub_Cost", "Sub_SAE", "Sub_Pareto"]]
            .head(5)
            .round(4)
            .to_string(index=False)
        )

    main_tier, main_fit = tiers[100]
    comparison = main_tier[
        ["Model", "Effort", "Provider", "Score", "Cost", "Source", "Cost Source", "Preliminary"]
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
        "Score",
        "Sub_Expected_Score",
        "Sub_SAE",
        "Sub_Pareto",
        "Source",
        "Cost Source",
        "Preliminary",
        "Provider",
        "Cost",
        "Subsidy_Multiplier",
        "API_Rank",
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
            **{f"Measured Only {tier}": direct[tier][cols] for tier in TIERS},
            "Provider Summary": providers,
            "Subsidy Multipliers": rules[rules.Model_Prefix.isin(prefixes)],
        },
    )
    save_chart(main_tier, main_fit, OUTPUT_DIR / "subscription_score_vs_cost_ranking.png", subscription=True)
    save_tier_comparison_chart(
        {f"${tier}/mo": ranked for tier, (ranked, _) in tiers.items()},
        OUTPUT_DIR / "subscription_tier_comparison.png",
    )


if __name__ == "__main__":
    main()
