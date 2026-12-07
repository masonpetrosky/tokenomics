"""
Tokenomics (Subscription-Adjusted): Individual Model Arena Score vs. Effective Subscription Cost.

Applies empirically measured per-model subscription subsidy multipliers (at the
normalized $100/month power-user tier: Claude Max $100, ChatGPT Pro 100 $100,
and Google AI Ultra 5x $99.99) to all 74 Anthropic, OpenAI, and Google
model/effort configurations from outputs/arena_score_vs_cost_ranking.csv.

Effective Subscription Cost = API Arena Cost / Subsidy Multiplier

Outputs:
  - outputs/subscription_model_ranking.xlsx
  - outputs/subscription_score_vs_cost_ranking.png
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
    # Match longest prefix first so "Claude Fable" matches before "Claude"
    matches = sub_rules[
        sub_rules["Model_Prefix"].apply(lambda pref: model_name.startswith(pref))
    ]
    if matches.empty:
        raise KeyError(f"No subscription subsidy rule matched model: {model_name}")
    return matches.iloc[matches["Model_Prefix"].str.len().argmax()]


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    api_df = pd.read_excel(API_RANKING_PATH, sheet_name="Ranking")
    sub_rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")

    # Filter to the 3 major subscription providers (Anthropic, OpenAI, Google)
    df = api_df[api_df["Provider"].isin(["Anthropic", "OpenAI", "Google"])].copy()
    df = df.reset_index(drop=True)

    # Re-rank within the 74-model 3-provider API subset for clean API vs Sub rank shift
    df["API_Rank_3P"] = (
        df["Score Above Expected"].rank(ascending=False, method="first").astype(int)
    )

    multipliers, weekly_eqs, tier_labels = [], [], []
    for m in df["Model"]:
        rule = match_subsidy(m, sub_rules)
        multipliers.append(rule["Subsidy_Multiplier"])
        weekly_eqs.append(rule["Weekly_API_Equiv_USD"])
        tier_labels.append(rule["Tier_Baseline"])

    df["Subsidy_Multiplier"] = multipliers
    df["Weekly_API_Equiv_USD"] = weekly_eqs
    df["Sub_Cost"] = df["Arena Cost"] / df["Subsidy_Multiplier"]
    df["Sub_Pareto"] = compute_pareto(df, "Sub_Cost", "Arena Score")

    # Fit expected frontier curve on the Subscription-Adjusted Pareto Frontier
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
        p0=[800, 750, 0.08],
        bounds=([-np.inf, 0, 0.01], [np.inf, np.inf, 1.5]),
        maxfev=10000,
    )
    yh_pow_p = power_law(x_p, *popt_pow)
    r2_pow = 1 - np.sum((y_p - yh_pow_p) ** 2) / tss_p
    rmse_pow = np.sqrt(np.mean((y_p - yh_pow_p) ** 2))

    print(
        f"Subscription-Adjusted Pareto Frontier (n = {len(pareto_df)} frontier of {len(df)} configs):"
    )
    print(
        f"  Semi-Log:  Score = {p_semi[1]:.2f} + {p_semi[0]:.2f} * ln(Sub_Cost)  "
        f"[R2 = {r2_semi:.4f}, RMSE = {rmse_semi:.2f}]"
    )
    print(
        f"  Power Law: Score = {popt_pow[0]:.2f} + {popt_pow[1]:.2f} * Sub_Cost^{popt_pow[2]:.4f}  "
        f"[R2 = {r2_pow:.4f}, RMSE = {rmse_pow:.2f}]\n"
    )

    # Use Power Law if it meaningfully improves on Semi-Log (p > 0.015), else Semi-Log
    use_power = (r2_pow > r2_semi + 0.003) and (popt_pow[2] > 0.015)
    if use_power:
        df["Sub_Expected_Score"] = power_law(df["Sub_Cost"].values, *popt_pow)
        fit_info = ("power", popt_pow, rmse_pow)
    else:
        df["Sub_Expected_Score"] = np.polyval(p_semi, np.log(df["Sub_Cost"].values))
        fit_info = ("semilog", p_semi, rmse_semi)

    df["Sub_SAE"] = df["Arena Score"] - df["Sub_Expected_Score"]

    ranked = df.sort_values("Sub_SAE", ascending=False).reset_index(drop=True)
    ranked["Sub_Rank"] = ranked.index + 1
    ranked["Rank_Shift_vs_API"] = ranked["API_Rank_3P"] - ranked["Sub_Rank"]

    # Provider summary
    print("=== Provider Summary (Subscription-Adjusted Score Above Expected) ===")
    prov_sum = (
        ranked.groupby("Provider")
        .agg(
            Configs=("Sub_SAE", "count"),
            API_Mean_SAE=("Score Above Expected", "mean"),
            Sub_Mean_SAE=("Sub_SAE", "mean"),
            Sub_Median_SAE=("Sub_SAE", "median"),
            Sub_Max_SAE=("Sub_SAE", "max"),
        )
        .sort_values("Sub_Mean_SAE", ascending=False)
    )
    print(prov_sum.round(1).to_string())

    print("\n=== TOP 20 (SUBSCRIPTION-ADJUSTED) ===")
    show_cols = [
        "Sub_Rank",
        "Rank_Shift_vs_API",
        "Model",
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
    print(ranked[show_cols].head(20).to_string(index=False))

    print("\n=== BOTTOM 10 (SUBSCRIPTION-ADJUSTED) ===")
    print(ranked[show_cols].tail(10).to_string(index=False))

    print("\n=== BIGGEST GAINERS & LOSERS (API -> SUBSCRIPTION) ===")
    print("Top 8 Gainers:")
    print(
        ranked.sort_values("Rank_Shift_vs_API", ascending=False)[
            ["Sub_Rank", "API_Rank_3P", "Rank_Shift_vs_API", "Model", "Effort", "Subsidy_Multiplier", "Sub_SAE"]
        ]
        .head(8)
        .to_string(index=False)
    )
    print("\nTop 8 Losers:")
    print(
        ranked.sort_values("Rank_Shift_vs_API", ascending=True)[
            ["Sub_Rank", "API_Rank_3P", "Rank_Shift_vs_API", "Model", "Effort", "Subsidy_Multiplier", "Sub_SAE"]
        ]
        .head(8)
        .to_string(index=False)
    )

    print(f"\n=== SUBSCRIPTION-ADJUSTED PARETO FRONTIER ({ranked['Sub_Pareto'].sum()} configs) ===")
    print(
        ranked[ranked["Sub_Pareto"]]
        .sort_values("Sub_Cost")[
            ["Sub_Rank", "Model", "Effort", "Sub_Cost", "Arena Score", "Sub_Expected_Score", "Sub_SAE", "Source"]
        ]
        .to_string(index=False)
    )

    # Save formatted Excel workbook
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
    out_df = ranked[out_cols].copy()
    out_df["Sub_Cost"] = out_df["Sub_Cost"].round(4)
    out_df["Sub_Expected_Score"] = out_df["Sub_Expected_Score"].round(1)
    out_df["Sub_SAE"] = out_df["Sub_SAE"].round(1)

    pareto_out = out_df[out_df["Sub_Pareto"]].sort_values("Sub_Cost").reset_index(drop=True)
    prov_out = prov_sum.round(1).reset_index()

    xlsx_path = OUTPUT_DIR / "subscription_model_ranking.xlsx"
    write_formatted_workbook(
        xlsx_path,
        {
            "Ranking": out_df,
            "Pareto Frontier": pareto_out,
            "Provider Summary": prov_out,
            "Subsidy Multipliers": sub_rules,
        },
    )

    # Save chart
    chart_path = OUTPUT_DIR / "subscription_score_vs_cost_ranking.png"
    save_chart(ranked, fit_info, chart_path)

    print(f"\nWrote {xlsx_path.relative_to(ROOT)}")
    print(f"Wrote {chart_path.relative_to(ROOT)}")


def write_formatted_workbook(path: Path, sheets: dict[str, pd.DataFrame]) -> None:
    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(bold=True, color="FFFFFF")
    num_formats = {
        "Rank_Shift_vs_API": "+0;-0;0",
        "Arena Cost": "$#,##0.00",
        "Subsidy_Multiplier": '0.0"x"',
        "Sub_Cost": "$#,##0.0000",
        "Arena Score": "0",
        "Sub_Expected_Score": "0.0",
        "Sub_SAE": "+0.0;-0.0;0.0",
        "API_Mean_SAE": "+0.0;-0.0;0.0",
        "Sub_Mean_SAE": "+0.0;-0.0;0.0",
        "Sub_Median_SAE": "+0.0;-0.0;0.0",
        "Sub_Max_SAE": "+0.0;-0.0;0.0",
        "Monthly_Price_USD": "$#,##0.00",
        "Weekly_API_Equiv_USD": "$#,##0.00",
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
                ws.column_dimensions[col_letter].width = min(max_len + 4, 48)


def save_chart(df: pd.DataFrame, fit_info: tuple, out_path: Path) -> None:
    fit_kind, params, frontier_rmse = fit_info
    pareto_df = df[df["Sub_Pareto"]].sort_values("Sub_Cost")

    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(16.8, 7.8), gridspec_kw={"width_ratios": [1.35, 1.0]}
    )
    fig.patch.set_facecolor("white")

    colors = {"Anthropic": "#D95F02", "Google": "#1B78D0", "OpenAI": "#1B9E77"}

    # --- Panel 1: Arena Score vs Effective Subscription Cost ---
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
    ax1.plot(
        x_grid,
        y_grid,
        color="#1E293B",
        linewidth=2.2,
        label=curve_lbl,
    )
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

    # --- Panel 2: Top 15 & Bottom 10 ---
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
    ax2.text(
        -238,
        9.75,
        "Top 15 vs. Frontier ↑",
        fontsize=8.2,
        color="#0F766E",
        ha="left",
        va="bottom",
        fontweight="bold",
    )
    ax2.text(
        102,
        9.25,
        "Bottom 10 vs. Frontier ↓",
        fontsize=8.2,
        color="#BE123C",
        ha="right",
        va="top",
        fontweight="bold",
    )

    for i, v in enumerate(vals):
        if v >= 0:
            ax2.text(
                v + 3,
                i,
                f"+{v:.1f}",
                va="center",
                ha="left",
                fontsize=8.0,
                color="#0F172A",
                fontweight="bold",
            )
        else:
            ax2.text(
                v - 3,
                i,
                f"{v:.1f}",
                va="center",
                ha="right",
                fontsize=8.0,
                color="#0F172A",
                fontweight="bold",
            )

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


if __name__ == "__main__":
    main()
