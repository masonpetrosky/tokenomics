"""
Tokenomics (Subscription-Adjusted): Individual Model Arena Score vs. Effective Subscription Cost.

Applies empirically measured SemiAnalysis per-model subscription subsidy multipliers
across three consumer tier baselines ($20/mo, $100/mo, and $200/mo) to all frontier-class
Anthropic, OpenAI, and Google configurations meeting the dynamic >=20% win-rate cutoff
using the same underlying quality and cost draws as analyze.py.
Each draw fits an Akaike-weighted (AICc) monotone-concave frontier across Semi-Log,
Box-Cox Power Law, and Shifted Log.

Outputs:
  - outputs/subscription_model_ranking.xlsx (Ranking, Pareto Frontier, Tier Comparison, Provider Summary, Subsidy Multipliers)
  - outputs/subscription_score_vs_cost_ranking.png ($100/mo baseline two-panel figure with MI uncertainty)
  - outputs/subscription_tier_comparison.png ($20 vs $100 vs $200 tier comparison chart with ±1 MI SD)
"""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import pandas as pd

from analyze import (
    effort_sensitivity,
    MIFrontierResult,
    SUPERSEDED_MODELS,
    compute_cohort_mask,
    compute_elo_cutoff,
    evaluate_mi_frontier,
    fit_imputation_model,
    generate_mi_draws,
    load_merged_dataset,
)
from quality import order_quality
from frontier import AkaikeFrontier, compute_pareto_mask, fit_akaike_frontier

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent
API_RANKING_PATH = ROOT / "outputs" / "arena_score_vs_cost_ranking.xlsx"
SUBSIDY_PATH = ROOT / "data" / "subscription_subsidies.xlsx"
OUTPUT_DIR = ROOT / "outputs"


def match_subsidy(model_name: str, sub_rules: pd.DataFrame) -> pd.Series:
    matches = sub_rules[
        sub_rules["Model_Prefix"].apply(lambda pref: model_name.startswith(pref))
    ]
    if matches.empty:
        raise KeyError(f"No subscription subsidy rule matched model: {model_name}")
    return matches.iloc[matches["Model_Prefix"].str.len().argmax()]


def fit_tier_mi(
    df_sub: pd.DataFrame,
    sub_indices: np.ndarray,
    score_draws: np.ndarray,
    cost_draws: np.ndarray,
    sub_rules: pd.DataFrame,
    mult_col: str,
) -> tuple[pd.DataFrame, MIFrontierResult, AkaikeFrontier, int]:
    df = df_sub.copy()
    mults = np.array([float(match_subsidy(m, sub_rules)[mult_col]) for m in df["Model"]], dtype=float)
    df["Subsidy_Multiplier"] = mults
    df["Sub_Cost"] = df["Arena Cost"].values / mults
    df["Sub_Pareto"] = compute_pareto_mask(df["Sub_Cost"].values, df["Arena Score"].values)

    pareto_df = df[df["Sub_Pareto"]].sort_values("Sub_Cost")
    pt_fit = fit_akaike_frontier(pareto_df["Sub_Cost"].values, pareto_df["Arena Score"].values)

    x_lo = max(float(df["Sub_Cost"].min()) * 0.75, 0.003)
    x_hi = float(df["Sub_Cost"].max()) * 1.35
    x_grid = np.geomspace(x_lo, x_hi, 200)
    mi_res = evaluate_mi_frontier(
        score_draws=score_draws,
        cost_draws=cost_draws,
        x_grid=x_grid,
        row_indices=sub_indices,
        cost_divisors=mults,
    )

    df["Mean Quality"] = mi_res.mean_quality
    df["Quality SD"] = mi_res.sd_quality
    df["Sub_Expected_Score"] = mi_res.mi_expected
    df["Sub_SAE"] = mi_res.mi_sae
    df["Sub_SAE_SD"] = mi_res.sae_sd
    df["Sub_CI_Low"] = mi_res.ci_lo
    df["Sub_CI_High"] = mi_res.ci_hi
    df["Sub_P_Pareto"] = mi_res.p_pareto
    df["P_Cheaper_Tie"] = mi_res.p_cheaper_tie

    ranked = df.sort_values("Sub_SAE", ascending=False).reset_index(drop=True)
    ranked["Sub_Rank"] = ranked.index + 1
    ranked["Rank_Shift_vs_API"] = ranked["API_Rank_3P"] - ranked["Sub_Rank"]
    return ranked, mi_res, pt_fit, len(pareto_df)


def save_main_chart(
    df: pd.DataFrame, mi_res: MIFrontierResult, out_path: Path, elo_cutoff: float
) -> None:
    pareto_df = df[df["Sub_Pareto"]].sort_values("Sub_Cost")
    w = mi_res.mean_weights

    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(17.0, 8.0), gridspec_kw={"width_ratios": [1.35, 1.0]}
    )
    fig.patch.set_facecolor("white")

    colors = {"Anthropic": "#D95F02", "Google": "#1B78D0", "OpenAI": "#1B9E77"}

    ax1.fill_between(
        mi_res.x_grid,
        mi_res.curve_mean - mi_res.curve_sd,
        mi_res.curve_mean + mi_res.curve_sd,
        color="#CBD5E1",
        alpha=0.45,
        label=f"Frontier ±1 SD ({mi_res.n_draws:,} draws)",
    )
    ax1.plot(
        mi_res.x_grid,
        mi_res.curve_mean,
        color="#1E293B",
        linewidth=2.2,
        label=(
            f"Mean fitted frontier\n"
            f"(SL {w[0]*100:.0f}% / BC {w[1]*100:.0f}% / ShL {w[2]*100:.0f}%)"
        ),
    )
    ax1.plot(
        pareto_df["Sub_Cost"],
        pareto_df["Arena Score"],
        color="#0F766E",
        linestyle="--",
        linewidth=1.4,
        alpha=0.85,
        label=f"Point Sub Pareto ({len(pareto_df)} configs)",
    )

    for prov, col in colors.items():
        sub_obs = df[(df["Provider"] == prov) & (df["Source"] == "Observed")]
        sub_est = df[(df["Provider"] == prov) & (df["Source"] != "Observed")]
        ax1.scatter(
            sub_obs["Sub_Cost"],
            sub_obs["Arena Score"],
            c=col,
            s=62,
            marker="o",
            edgecolors="white",
            linewidth=0.8,
            zorder=4,
            label=f"{prov} (Obs)",
        )
        ax1.scatter(
            sub_est["Sub_Cost"],
            sub_est["Arena Score"],
            facecolors="none",
            edgecolors=col,
            s=46,
            marker="o",
            linewidth=1.4,
            alpha=0.85,
            zorder=3,
            label=f"{prov} (Est)",
        )

    callouts = [
        ("GPT-6.3 Astra", "medium", (-16, 29), "right"),
        ("GPT-6.3 Astra", "low", (12, -14), "left"),
        ("GPT-6.3 Astra", "high", (-26, 20), "right"),
        ("GPT-6.3 Astra", "xhigh", (-33, 33), "right"),
        ("GPT-6.3 Astra", "max", (-23, 46), "right"),
        ("Claude Fable 5.2", "max", (4, -24), "center"),
        ("Claude Fable 5.2", "high", (-30, 30), "right"),
        ("Claude Fable 5.2", "medium", (14, -14), "left"),
        ("Claude Opus 5.5", "xhigh", (10, -34), "left"),
        ("Gemini 4 Neon", "xhigh", (21, -5), "left"),
        ("Gemini 4 Carbon", "high", (12, -12), "left"),
        ("Claude Sonnet 5.5", "max", (12, -14), "left"),
        ("GPT-6.1 Sol", "medium", (10, -14), "left"),
    ]
    for m_name, eff, offset, ha in callouts:
        sub_r = df[(df["Model"] == m_name) & (df["Effort"] == eff)]
        if sub_r.empty:
            continue
        r = sub_r.iloc[0]
        short_label = f"{m_name} ({eff})\n{r['Sub_SAE']:+.0f} ± {r['Sub_SAE_SD']:.0f} Elo"
        ax1.annotate(
            short_label,
            xy=(r["Sub_Cost"], r["Arena Score"]),
            xytext=offset,
            textcoords="offset points",
            fontsize=7.7,
            fontweight="bold" if abs(r["Sub_SAE"]) > 85 else "normal",
            color="#0F172A",
            ha=ha,
            va="center",
            arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.75),
        )

    ax1.set_xscale("log")
    ax1.set_xlim(0.004, 1.5)
    ax1.set_ylim(int(np.floor(elo_cutoff)) - 12, int(np.ceil(df["Arena Score"].max())) + 34)
    ax1.xaxis.set_major_formatter(
        ticker.FuncFormatter(lambda v, _: f"${v:.3f}" if v < 0.01 else f"${v:g}")
    )
    ax1.set_xlabel(
        "Effective Subscription Cost per Arena Benchmark (USD, log scale; $100/mo Tier)",
        fontsize=10.5,
        fontweight="bold",
    )
    ax1.set_ylabel("Arena Score (Elo)", fontsize=11, fontweight="bold")
    ax1.set_title(
        f"Subscription score vs. cost • Ordered effort • ≥{elo_cutoff:.1f} Elo • {len(df)} settings • {mi_res.n_draws:,} draws",
        fontsize=10.8,
        fontweight="bold",
        pad=10,
    )
    ax1.grid(True, which="major", linestyle=":", alpha=0.55)
    ax1.legend(loc="lower right", fontsize=7.6, ncol=2, framealpha=0.95)

    top15 = df.head(15)
    bot10 = df.tail(10)
    comb = pd.concat([top15, bot10]).iloc[::-1]

    labels = [
        f"{r['Model']} ({r['Effort']}) [{r['Subsidy_Multiplier']:g}x]"
        for _, r in comb.iterrows()
    ]
    vals = comb["Sub_SAE"].values
    sds = comb["Sub_SAE_SD"].values
    bar_colors = ["#0D9488" if v >= 0 else "#E11D48" for v in vals]

    y_pos = np.arange(len(comb))
    ax2.barh(
        y_pos,
        vals,
        xerr=sds,
        color=bar_colors,
        height=0.68,
        alpha=0.88,
        error_kw=dict(ecolor="#334155", elinewidth=1.0, capsize=2.2, alpha=0.75),
    )
    ax2.axvline(0, color="#1E293B", linewidth=1.1)
    ax2.axhline(9.5, color="#94A3B8", linestyle="--", linewidth=1.0)
    x_left = min(-200.0, float((vals - sds).min()) - 52.0)
    x_right = max(125.0, float((vals + sds).max()) + 65.0)
    ax2.text(x_left + 10, 9.75, "Top 15 vs. Frontier ↑", fontsize=8.2, color="#0F766E", ha="left", va="bottom", fontweight="bold")
    ax2.text(x_right - 6, 9.25, "Bottom 10 vs. Frontier ↓", fontsize=8.2, color="#BE123C", ha="right", va="top", fontweight="bold")

    for i, (v, sd) in enumerate(zip(vals, sds)):
        if v >= 0:
            ax2.text(v + sd + 3.5, i, f"+{v:.1f}", va="center", ha="left", fontsize=7.9, color="#0F172A", fontweight="bold")
        else:
            ax2.text(v - sd - 3.5, i, f"{v:.1f}", va="center", ha="right", fontsize=7.9, color="#0F172A", fontweight="bold")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=8.0)
    ax2.set_xlim(x_left, x_right)
    ax2.set_xlabel("Mean Elo Above / Below Frontier (±1 SD)", fontsize=10.5, fontweight="bold")
    ax2.set_title(
        "Top 15 & Bottom 10 Relative to Frontier\n([Nx] = Subsidy Multiplier • bars ±1 SD)",
        fontsize=11.6,
        fontweight="bold",
        pad=10,
    )
    ax2.grid(True, axis="x", linestyle=":", alpha=0.55)

    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_tier_comparison_chart(
    tier_dfs: dict[str, pd.DataFrame], tier_mis: dict[str, MIFrontierResult], out_path: Path
) -> None:
    """Three-panel comparison of Top 10 models across $20, $100, and $200 tiers with ±1 MI SD."""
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
        mi = tier_mis[tier_name]
        w = mi.mean_weights
        top10 = df_t.head(10).iloc[::-1]
        y_pos = np.arange(len(top10))
        bar_cols = [colors[p] for p in top10["Provider"]]
        vals = top10["Sub_SAE"].values
        sds = top10["Sub_SAE_SD"].values
        labels = [
            f"{r['Model']} ({r['Effort']}) [{r['Subsidy_Multiplier']:g}x]"
            for _, r in top10.iterrows()
        ]
        ax.barh(
            y_pos,
            vals,
            xerr=sds,
            color=bar_cols,
            height=0.66,
            alpha=0.88,
            error_kw=dict(ecolor="#334155", elinewidth=0.95, capsize=2.0, alpha=0.72),
        )
        ax.axvline(0, color="#1E293B", linewidth=1.0)
        for i, (v, sd) in enumerate(zip(vals, sds)):
            if v >= 0:
                ax.text(v + sd + 1.8, i, f"+{v:.1f}", va="center", ha="left", fontsize=8.0, fontweight="bold", color="#0F172A")
            else:
                ax.text(v - sd - 1.8, i, f"{v:.1f}", va="center", ha="right", fontsize=8.0, fontweight="bold", color="#0F172A")
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, fontsize=8.1)
        x_lo = min(-26.0, float((vals - sds).min()) - 22.0)
        x_hi = max(float((vals + sds).max()) + 18.0, 56.0)
        ax.set_xlim(x_lo, x_hi)
        ax.set_xlabel("Mean Elo vs. Tier Frontier (±1 SD)", fontsize=9.6, fontweight="bold")
        ax.set_title(
            f"{tier_name} Tier (SL {w[0]*100:.0f}% / BC {w[1]*100:.0f}% / ShL {w[2]*100:.0f}%)\n({plan_subtitles[tier_name]})",
            fontsize=10.0,
            fontweight="bold",
            pad=8,
        )
        ax.grid(True, axis="x", linestyle=":", alpha=0.55)

    handles = [
        plt.Rectangle((0, 0), 1, 1, color=col, alpha=0.9, label=prov)
        for prov, col in colors.items()
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=9.5, frameon=True, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle(
        "Top 10 settings by mean Elo above the fitted frontier at each subscription tier (±1 SD)",
        fontsize=12.8,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def write_formatted_workbook(path: Path, sheets: dict[str, pd.DataFrame]) -> None:
    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(bold=True, color="FFFFFF")
    num_formats = {
        "Rank_Shift_vs_API": "+0;-0;0",
        "Arena Cost": "$#,##0.00",
        "Subsidy_Multiplier": '0.0"x"',
        "Sub_Mult_20": '0.0"x"',
        "Sub_Mult_100": '0.0"x"',
        "Sub_Mult_200": '0.0"x"',
        "Sub_Cost": "$#,##0.0000",
        "Arena Score": "0.0",
        "Mean Quality": "0.0",
        "Quality SD": "0.0",
        "Ordered_P": "0.0%",
        "Unconstrained_P": "0.0%",
        "Ordered_SAE": "+0.0;-0.0;0.0",
        "Unconstrained_SAE": "+0.0;-0.0;0.0",
        "Sub_Expected_Score": "0.0",
        "Sub_SAE": "+0.0;-0.0;0.0",
        "Sub_SAE_SD": "0.0",
        "Sub_CI_Low": "+0.0;-0.0;0.0",
        "Sub_CI_High": "+0.0;-0.0;0.0",
        "Sub_P_Pareto": "0.0%",
        "P_Cheaper_Tie": "0.0%",
        "SAE_20": "+0.0;-0.0;0.0",
        "SAE_100": "+0.0;-0.0;0.0",
        "SAE_200": "+0.0;-0.0;0.0",
        "API_Mean_SAE": "+0.0;-0.0;0.0",
        "Sub_Mean_SAE": "+0.0;-0.0;0.0",
        "Sub_Median_SAE": "+0.0;-0.0;0.0",
        "Sub_Max_SAE": "+0.0;-0.0;0.0",
    }
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        writer.book.calculation.calcMode = "autoNoTable"
        writer.book.calculation.iterate = True
        writer.book.calculation.iterateCount = 100
        writer.book.calculation.iterateDelta = 0.001
        writer.book.calculation.fullCalcOnLoad = True
        for sheet_name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=sheet_name, index=False)
            ws = writer.sheets[sheet_name]
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            for col_idx, col_name in enumerate(frame.columns, start=1):
                col_letter = get_column_letter(col_idx)
                fmt = num_formats.get(col_name)
                if fmt:
                    for r_idx in range(2, len(frame) + 2):
                        cell = ws[f"{col_letter}{r_idx}"]
                        if col_name == "Arena Cost" and isinstance(cell.value, (int, float)) and 0 < cell.value < 0.10:
                            cell.number_format = "$#,##0.0000"
                        elif col_name == "Arena Score" and isinstance(cell.value, (int, float)) and abs(cell.value - round(cell.value)) < 1e-6:
                            cell.number_format = "0"
                        else:
                            cell.number_format = fmt
                max_len = max(
                    len(str(col_name)),
                    frame[col_name].fillna("").astype(str).map(len).max() if len(frame) else 0,
                )
                ws.column_dimensions[col_letter].width = min(max_len + 4, 56)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df_raw = load_merged_dataset()
    df_all, imp_model = fit_imputation_model(df_raw, verbose=False)
    raw_draws, cost_draws = generate_mi_draws(imp_model, ordered=False)
    score_draws = order_quality(raw_draws, imp_model.quality)

    api_df = pd.read_excel(API_RANKING_PATH, sheet_name="Ranking")
    sub_rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")

    # Map API MI SAE from outputs/arena_score_vs_cost_ranking.xlsx to cohort rows
    api_sae_map = {
        (r["Model"], r["Effort"]): float(r["Score Above Expected"]) for _, r in api_df.iterrows()
    }
    df_all["Score Above Expected"] = [
        api_sae_map.get((m, e), np.nan) for m, e in zip(df_all["Model"], df_all["Effort"])
    ]

    active_scores = df_all.loc[~df_all["Model"].isin(SUPERSEDED_MODELS), "Arena Score"].values
    elo_cutoff = compute_elo_cutoff(active_scores)
    sub_mask = (
        df_all["Provider"].isin(["Anthropic", "OpenAI", "Google"]).values
        & compute_cohort_mask(df_all, elo_cutoff)
    )
    sub_indices = np.where(sub_mask)[0]
    df_sub = df_all.iloc[sub_indices].copy().reset_index(drop=True)
    df_sub["API_Rank_3P"] = (
        df_sub["Score Above Expected"].rank(ascending=False, method="first").astype(int)
    )

    r20, mi20, pt20, n20 = fit_tier_mi(df_sub, sub_indices, score_draws, cost_draws, sub_rules, "Sub_Mult_20")
    r100, mi100, pt100, n100 = fit_tier_mi(df_sub, sub_indices, score_draws, cost_draws, sub_rules, "Sub_Mult_100")
    r200, mi200, pt200, n200 = fit_tier_mi(df_sub, sub_indices, score_draws, cost_draws, sub_rules, "Sub_Mult_200")

    comparisons = []
    for tier, result in [(20, mi20), (100, mi100), (200, mi200)]:
        _, control, _, _ = fit_tier_mi(df_sub, sub_indices, raw_draws, cost_draws,
                                       sub_rules, f"Sub_Mult_{tier}")
        table = effort_sensitivity(df_sub, result, control)
        table.insert(0, "Tier", f"${tier}/mo")
        comparisons.append(table)

    for label, mi, pt, n_par, r_df in [
        ("$20/mo", mi20, pt20, n20, r20),
        ("$100/mo", mi100, pt100, n100, r100),
        ("$200/mo", mi200, pt200, n200, r200),
    ]:
        w = mi.mean_weights
        print(
            f"=== {label} Tier (Point frontier n={n_par}, MI mean n={mi.mean_n_pareto:.1f} | "
            f"MI RMSE={mi.mean_frontier_rmse:.1f} Elo | MI Weights: SL {w[0]*100:.1f}%, BC {w[1]*100:.1f}%, ShL {w[2]*100:.1f}%) ==="
        )
        for c, wt in zip(pt.candidates, pt.weights):
            print(f"    Pt {c.name:16s}: {c.equation:34s} R2={c.r2:.4f} RMSE={c.rmse:5.2f} AICc={c.aicc:6.2f} w={wt*100:5.1f}%")
        print(
            r_df[
                ["Sub_Rank", "Model", "Effort", "Subsidy_Multiplier", "Sub_Cost", "Arena Score", "Sub_SAE", "Sub_SAE_SD", "Sub_P_Pareto"]
            ]
            .head(5)
            .to_string(index=False, float_format=lambda v: f"{v:.4f}" if abs(v) < 1 else f"{v:.1f}")
        )
        print()

    tier_comp = r100[["Model", "Provider", "Effort", "Arena Score", "Arena Cost", "Sub_Rank", "Sub_SAE"]].rename(
        columns={"Sub_Rank": "Rank_100", "Sub_SAE": "SAE_100"}
    )
    tier_comp = tier_comp.merge(
        r20[["Model", "Effort", "Sub_Rank", "Sub_SAE"]].rename(columns={"Sub_Rank": "Rank_20", "Sub_SAE": "SAE_20"}),
        on=["Model", "Effort"],
    )
    tier_comp = tier_comp.merge(
        r200[["Model", "Effort", "Sub_Rank", "Sub_SAE"]].rename(columns={"Sub_Rank": "Rank_200", "Sub_SAE": "SAE_200"}),
        on=["Model", "Effort"],
    )
    tier_comp = tier_comp[
        ["Model", "Provider", "Effort", "Arena Score", "Arena Cost", "Rank_20", "SAE_20", "Rank_100", "SAE_100", "Rank_200", "SAE_200"]
    ].copy()
    for c in ["SAE_20", "SAE_100", "SAE_200"]:
        tier_comp[c] = tier_comp[c].round(1)

    prov_sum = (
        r100.groupby("Provider")
        .agg(
            Configs=("Sub_SAE", "count"),
            API_Mean_SAE=("Score Above Expected", "mean"),
            Sub_Mean_SAE=("Sub_SAE", "mean"),
            Sub_Median_SAE=("Sub_SAE", "median"),
            Sub_Max_SAE=("Sub_SAE", "max"),
        )
        .sort_values("Sub_Mean_SAE", ascending=False)
        .round(1)
        .reset_index()
    )

    out_cols = [
        "Sub_Rank",
        "API_Rank_3P",
        "Rank_Shift_vs_API",
        "Model",
        "Provider",
        "Effort",
        "Arena Cost",
        "Subsidy_Multiplier",
        "Sub_Cost",
        "Arena Score",
        "Arena_CI_Low",
        "Arena_CI_High",
        "Mean Quality",
        "Quality SD",
        "Sub_Expected_Score",
        "Sub_SAE",
        "Sub_SAE_SD",
        "Sub_CI_Low",
        "Sub_CI_High",
        "Sub_P_Pareto",
        "P_Cheaper_Tie",
        "Source",
        "Sub_Pareto",
    ]
    out_df = r100[out_cols].copy()
    pareto_out = out_df[out_df["Sub_Pareto"]].sort_values("Sub_Cost").reset_index(drop=True)

    active_prefixes = {match_subsidy(m, sub_rules)["Model_Prefix"] for m in df_sub["Model"].unique()}
    active_sub_rules = sub_rules[sub_rules["Model_Prefix"].isin(active_prefixes)].reset_index(drop=True)

    xlsx_path = OUTPUT_DIR / "subscription_model_ranking.xlsx"
    write_formatted_workbook(
        xlsx_path,
        {
            "Ranking": out_df,
            "Pareto Frontier": pareto_out,
            "Tier Comparison": tier_comp,
            "Provider Summary": prov_sum,
            "Subsidy Multipliers": active_sub_rules,
            "Effort Sensitivity": pd.concat(comparisons, ignore_index=True),
        },
    )

    save_main_chart(r100, mi100, OUTPUT_DIR / "subscription_score_vs_cost_ranking.png", elo_cutoff=elo_cutoff)
    save_tier_comparison_chart(
        {"$20/mo": r20, "$100/mo": r100, "$200/mo": r200},
        {"$20/mo": mi20, "$100/mo": mi100, "$200/mo": mi200},
        OUTPUT_DIR / "subscription_tier_comparison.png",
    )
    print(f"Wrote {xlsx_path.relative_to(ROOT)}")
    print("Wrote outputs/subscription_score_vs_cost_ranking.png")
    print("Wrote outputs/subscription_tier_comparison.png")


if __name__ == "__main__":
    main()
