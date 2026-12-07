"""
Tokenomics (Subscription-Adjusted): Individual Model Arena Score vs. Effective Subscription Cost.

Applies empirically measured per-model subscription subsidy multipliers across
three consumer tier baselines ($20/mo, $100/mo, and $200/mo) to all 74
Anthropic, OpenAI, and Google configurations from outputs/arena_score_vs_cost_ranking.xlsx.

Outputs:
  - outputs/subscription_model_ranking.xlsx (Ranking, Pareto Frontier, Provider Summary, Tier Comparison, Subsidy Multipliers)
  - outputs/subscription_score_vs_cost_ranking.png ($100/mo baseline two-panel figure)
  - outputs/subscription_tier_comparison.png ($20 vs $100 vs $200 tier comparison chart)
"""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import pandas as pd
from scipy.optimize import curve_fit

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent
API_RANKING_PATH = ROOT / "outputs" / "arena_score_vs_cost_ranking.xlsx"
SUBSIDY_PATH = ROOT / "data" / "subscription_subsidies.xlsx"
OUTPUT_DIR = ROOT / "outputs"


def power_law(cost: np.ndarray, a: float, b: float, p: float) -> np.ndarray:
    return a + b * (cost ** p)


def compute_pareto(df: pd.DataFrame, cost_col: str, score_col: str) -> pd.Series:
    df_sorted = df.sort_values([cost_col, score_col], ascending=[True, False])
    pareto_idx = []
    best_score = -np.inf
    for idx, row in df_sorted.iterrows():
        if row[score_col] > best_score:
            pareto_idx.append(idx)
            best_score = row[score_col]
    return df.index.isin(pareto_idx)


def match_subsidy(model_name: str, sub_rules: pd.DataFrame) -> pd.Series:
    matches = sub_rules[
        sub_rules["Model_Prefix"].apply(lambda pref: model_name.startswith(pref))
    ]
    if matches.empty:
        raise KeyError(f"No subscription subsidy rule matched model: {model_name}")
    return matches.iloc[matches["Model_Prefix"].str.len().argmax()]


def fit_tier(df_base: pd.DataFrame, sub_rules: pd.DataFrame, mult_col: str) -> tuple[pd.DataFrame, tuple]:
    df = df_base.copy()
    df["Subsidy_Multiplier"] = [match_subsidy(m, sub_rules)[mult_col] for m in df["Model"]]
    df["Sub_Cost"] = df["Arena Cost"] / df["Subsidy_Multiplier"]
    df["Sub_Pareto"] = compute_pareto(df, "Sub_Cost", "Arena Score")

    pareto_df = df[df["Sub_Pareto"]].copy()
    x_p = pareto_df["Sub_Cost"].values
    lx_p = np.log(x_p)
    y_p = pareto_df["Arena Score"].values
    tss_p = np.sum((y_p - y_p.mean()) ** 2)

    p_semi = np.polyfit(lx_p, y_p, 1)
    yh_semi_p = np.polyval(p_semi, lx_p)
    r2_semi = 1 - np.sum((y_p - yh_semi_p) ** 2) / tss_p
    rmse_semi = np.sqrt(np.mean((y_p - yh_semi_p) ** 2))

    popt_pow, _ = curve_fit(
        power_law,
        x_p,
        y_p,
        p0=[500, 1000, 0.08],
        bounds=([-np.inf, 0, 0.01], [np.inf, np.inf, 1.5]),
        maxfev=10000,
    )
    yh_pow_p = power_law(x_p, *popt_pow)
    r2_pow = 1 - np.sum((y_p - yh_pow_p) ** 2) / tss_p
    rmse_pow = np.sqrt(np.mean((y_p - yh_pow_p) ** 2))

    use_power = (r2_pow > r2_semi + 0.003) and (popt_pow[2] > 0.015)
    if use_power:
        df["Sub_Expected_Score"] = power_law(df["Sub_Cost"].values, *popt_pow)
        fit_info = ("power", popt_pow, rmse_pow, r2_pow, len(pareto_df))
    else:
        df["Sub_Expected_Score"] = np.polyval(p_semi, np.log(df["Sub_Cost"].values))
        fit_info = ("semilog", p_semi, rmse_semi, r2_semi, len(pareto_df))

    df["Sub_SAE"] = df["Arena Score"] - df["Sub_Expected_Score"]
    ranked = df.sort_values("Sub_SAE", ascending=False).reset_index(drop=True)
    ranked["Sub_Rank"] = ranked.index + 1
    ranked["Rank_Shift_vs_API"] = ranked["API_Rank_3P"] - ranked["Sub_Rank"]
    return ranked, fit_info


def save_main_chart(df: pd.DataFrame, fit_info: tuple, out_path: Path) -> None:
    fit_kind, params, frontier_rmse, _, _ = fit_info
    pareto_df = df[df["Sub_Pareto"]].sort_values("Sub_Cost")

    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(16.8, 7.8), gridspec_kw={"width_ratios": [1.35, 1.0]}
    )
    fig.patch.set_facecolor("white")

    colors = {"Anthropic": "#D95F02", "Google": "#1B78D0", "OpenAI": "#1B9E77", "Muse": "#7570B3"}

    x_grid = np.geomspace(0.0003, 0.80, 300)
    if fit_kind == "power":
        y_grid = power_law(x_grid, *params)
        curve_lbl = f"Frontier Power-Law\n({params[0]:.1f} + {params[1]:.1f}·C^{params[2]:.3f})"
    else:
        y_grid = np.polyval(params, np.log(x_grid))
        curve_lbl = f"Frontier Semi-Log\n({params[1]:.1f} + {params[0]:.1f}·ln(C))"

    ax1.fill_between(
        x_grid,
        y_grid - frontier_rmse,
        y_grid + frontier_rmse,
        color="#CBD5E1",
        alpha=0.35,
        label=f"±1 Frontier RMSE (±{frontier_rmse:.0f} Elo)",
    )
    ax1.plot(x_grid, y_grid, color="#1E293B", linewidth=2.2, label=curve_lbl)
    ax1.plot(
        pareto_df["Sub_Cost"],
        pareto_df["Arena Score"],
        color="#0F766E",
        linestyle="--",
        linewidth=1.4,
        alpha=0.85,
        label=f"Sub Pareto Frontier ({len(pareto_df)} configs)",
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
        ("Claude Fable 5.2", "max", (-10, 8), "right"),
        ("Claude Fable 5.2", "high", (-10, 8), "right"),
        ("Claude Fable 5.2", "medium", (12, 8), "left"),
        ("Claude Opus 5.5", "xhigh", (-12, 10), "right"),
        ("Claude Opus 5.5", "max", (12, -12), "left"),
        ("Gemini 4 Neon", "medium", (-12, 12), "right"),
        ("Gemini 4 Carbon", "high", (12, -2), "left"),
        ("GPT-6.1 Sol", "medium", (-12, 12), "right"),
        ("Muse Ember", "max", (10, 14), "left"),
        ("GPT-6 Astra", "max", (10, -14), "left"),
        ("Claude Opus 5", "max", (10, -10), "left"),
    ]
    for m_name, eff, offset, ha in callouts:
        sub_r = df[(df["Model"] == m_name) & (df["Effort"] == eff)]
        if sub_r.empty:
            continue
        r = sub_r.iloc[0]
        short_label = f"{m_name} ({eff})\n{r['Sub_SAE']:+.0f} Elo"
        ax1.annotate(
            short_label,
            xy=(r["Sub_Cost"], r["Arena Score"]),
            xytext=offset,
            textcoords="offset points",
            fontsize=7.9,
            fontweight="bold" if abs(r["Sub_SAE"]) > 85 else "normal",
            color="#0F172A",
            ha=ha,
            va="center",
            arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.75),
        )

    ax1.set_xscale("log")
    ax1.set_xlim(0.00028, 0.95)
    ax1.set_ylim(995, 1468)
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
        f"Subscription-Adjusted Arena Score vs. Cost (n = {len(df)}, {len(pareto_df)} Frontier)",
        fontsize=12.0,
        fontweight="bold",
        pad=10,
    )
    ax1.grid(True, which="major", linestyle=":", alpha=0.55)
    ax1.legend(loc="lower right", fontsize=7.8, ncol=2, framealpha=0.95)

    top15 = df.head(15)
    bot10 = df.tail(10)
    comb = pd.concat([top15, bot10]).iloc[::-1]

    labels = [
        f"{r['Model']} ({r['Effort']}) [{round(r['Subsidy_Multiplier'])}x]"
        for _, r in comb.iterrows()
    ]
    vals = comb["Sub_SAE"].values
    bar_colors = ["#0D9488" if v >= 0 else "#E11D48" for v in vals]

    y_pos = np.arange(len(comb))
    ax2.barh(y_pos, vals, color=bar_colors, height=0.70, alpha=0.9)
    ax2.axvline(0, color="#1E293B", linewidth=1.1)
    ax2.axhline(9.5, color="#94A3B8", linestyle="--", linewidth=1.0)
    ax2.text(-238, 9.75, "Top 15 vs. Frontier ↑", fontsize=8.2, color="#0F766E", ha="left", va="bottom", fontweight="bold")
    ax2.text(102, 9.25, "Bottom 10 vs. Frontier ↓", fontsize=8.2, color="#BE123C", ha="right", va="top", fontweight="bold")

    for i, v in enumerate(vals):
        if v >= 0:
            ax2.text(v + 3, i, f"+{v:.1f}", va="center", ha="left", fontsize=8.0, color="#0F172A", fontweight="bold")
        else:
            ax2.text(v - 3, i, f"{v:.1f}", va="center", ha="right", fontsize=8.0, color="#0F172A", fontweight="bold")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=8.1)
    ax2.set_xlim(-248, 108)
    ax2.set_xlabel("Elo Above / Below Subscription Frontier", fontsize=10.5, fontweight="bold")
    ax2.set_title(
        "Top 15 & Bottom 10 Relative to Frontier\n([Nx] = Model Subsidy Multiplier)",
        fontsize=12.0,
        fontweight="bold",
        pad=10,
    )
    ax2.grid(True, axis="x", linestyle=":", alpha=0.55)

    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_tier_comparison_chart(
    tier_dfs: dict[str, pd.DataFrame], out_path: Path
) -> None:
    """Three-panel comparison of Top 10 models across $20, $100, and $200 tiers."""
    colors = {"Anthropic": "#D95F02", "Google": "#1B78D0", "OpenAI": "#1B9E77", "Muse": "#7570B3"}
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, axes = plt.subplots(1, 3, figsize=(17.5, 6.2), sharey=False)
    fig.patch.set_facecolor("white")

    titles = {
        "$20/mo": "$20/mo Tier\n(Claude Pro / AI Pro / Plus)",
        "$100/mo": "$100/mo Tier\n(Claude Max / Ultra 5x / Pro 100)",
        "$200/mo": "$200/mo Tier\n(Claude Ultra / Ultra 20x / Pro 200)",
    }

    for ax, (tier_name, df_t) in zip(axes, tier_dfs.items()):
        top10 = df_t.head(10).iloc[::-1]
        y_pos = np.arange(len(top10))
        bar_cols = [colors[p] for p in top10["Provider"]]
        vals = top10["Sub_SAE"].values
        labels = [
            f"{r['Model']} ({r['Effort']}) [{round(r['Subsidy_Multiplier'])}x]"
            for _, r in top10.iterrows()
        ]
        ax.barh(y_pos, vals, color=bar_cols, height=0.68, alpha=0.9)
        ax.axvline(0, color="#1E293B", linewidth=1.0)
        for i, v in enumerate(vals):
            if v >= 0:
                ax.text(v + 1.2, i, f"+{v:.1f}", va="center", ha="left", fontsize=8.2, fontweight="bold", color="#0F172A")
            else:
                ax.text(v - 1.2, i, f"{v:.1f}", va="center", ha="right", fontsize=8.2, fontweight="bold", color="#0F172A")
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, fontsize=8.2)
        ax.set_xlim(-10, max(vals.max() + 14, 48))
        ax.set_xlabel("Elo vs. Tier Frontier", fontsize=9.8, fontweight="bold")
        ax.set_title(titles[tier_name], fontsize=11.0, fontweight="bold", pad=8)
        ax.grid(True, axis="x", linestyle=":", alpha=0.55)

    # Shared provider legend at bottom
    handles = [
        plt.Rectangle((0, 0), 1, 1, color=col, alpha=0.9, label=prov)
        for prov, col in colors.items()
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=9.5, frameon=True, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle(
        "Subscription Tier Sensitivity: Top 10 Models by Elo vs. Tier Frontier",
        fontsize=13.2,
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
        "Arena Score": "0",
        "Sub_Expected_Score": "0.0",
        "Sub_SAE": "+0.0;-0.0;0.0",
        "SAE_20": "+0.0;-0.0;0.0",
        "SAE_100": "+0.0;-0.0;0.0",
        "SAE_200": "+0.0;-0.0;0.0",
        "API_Mean_SAE": "+0.0;-0.0;0.0",
        "Sub_Mean_SAE": "+0.0;-0.0;0.0",
        "Sub_Median_SAE": "+0.0;-0.0;0.0",
        "Sub_Max_SAE": "+0.0;-0.0;0.0",
    }
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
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
                        ws[f"{col_letter}{r_idx}"].number_format = fmt
                max_len = max(
                    len(str(col_name)),
                    frame[col_name].astype(str).map(len).max() if len(frame) else 0,
                )
                ws.column_dimensions[col_letter].width = min(max_len + 4, 56)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    api_df = pd.read_excel(API_RANKING_PATH, sheet_name="Ranking")
    sub_rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")

    df_base = api_df[api_df["Provider"].isin(["Anthropic", "OpenAI", "Google", "Muse"])].copy().reset_index(drop=True)
    df_base["API_Rank_3P"] = (
        df_base["Score Above Expected"].rank(ascending=False, method="first").astype(int)
    )

    r20, f20 = fit_tier(df_base, sub_rules, "Sub_Mult_20")
    r100, f100 = fit_tier(df_base, sub_rules, "Sub_Mult_100")
    r200, f200 = fit_tier(df_base, sub_rules, "Sub_Mult_200")

    for label, finfo, r_df in [("$20/mo", f20, r20), ("$100/mo", f100, r100), ("$200/mo", f200, r200)]:
        kind, params, rmse, r2, n_par = finfo
        print(f"=== {label} Tier ({n_par} frontier configs, {kind}, R2={r2:.4f}, RMSE={rmse:.1f}) ===")
        print(r_df[["Sub_Rank", "Model", "Effort", "Subsidy_Multiplier", "Sub_Cost", "Arena Score", "Sub_SAE"]].head(5).to_string(index=False))
        print()

    # Build 3-tier side-by-side comparison table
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
        "Sub_Expected_Score",
        "Sub_SAE",
        "Source",
        "Sub_Pareto",
    ]
    out_df = r100[out_cols].copy()
    out_df["Sub_Cost"] = out_df["Sub_Cost"].round(4)
    out_df["Sub_Expected_Score"] = out_df["Sub_Expected_Score"].round(1)
    out_df["Sub_SAE"] = out_df["Sub_SAE"].round(1)
    pareto_out = out_df[out_df["Sub_Pareto"]].sort_values("Sub_Cost").reset_index(drop=True)

    xlsx_path = OUTPUT_DIR / "subscription_model_ranking.xlsx"
    write_formatted_workbook(
        xlsx_path,
        {
            "Ranking": out_df,
            "Pareto Frontier": pareto_out,
            "Tier Comparison": tier_comp,
            "Provider Summary": prov_sum,
            "Subsidy Multipliers": sub_rules,
        },
    )

    save_main_chart(r100, f100, OUTPUT_DIR / "subscription_score_vs_cost_ranking.png")
    save_tier_comparison_chart(
        {"$20/mo": r20, "$100/mo": r100, "$200/mo": r200},
        OUTPUT_DIR / "subscription_tier_comparison.png",
    )
    print(f"Wrote {xlsx_path.relative_to(ROOT)}")
    print("Wrote outputs/subscription_score_vs_cost_ranking.png")
    print("Wrote outputs/subscription_tier_comparison.png")


if __name__ == "__main__":
    main()
