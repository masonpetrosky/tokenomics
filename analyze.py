"""Rank settings by quality and per-task cost from the rolling AA snapshot."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import ticker
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from aa import load_snapshot, score_snapshot
from frontier import (
    BUDGET_HIGH,
    BUDGET_LOW,
    BudgetFit,
    compute_pareto_mask,
    fit_budget_frontier,
)

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "outputs"
API_RANKING_PATH = OUTPUT_DIR / "aa_score_vs_cost_ranking.xlsx"

# Providers with subscription multiples and their own color. All others are grouped as Other.
PROVIDER_COLORS = {
    "Anthropic": "#D95F02",
    "Google": "#1B78D0",
    "OpenAI": "#1B9E77",
    "Muse": "#7570B3",
}
GROUP_COLORS = {**PROVIDER_COLORS, "Other": "#64748B"}


def load_dataset():
    data, references = score_snapshot(load_snapshot())
    data["PGrp"] = data.Provider.where(data.Provider.isin(PROVIDER_COLORS), "Other")
    return data, references


def rank_settings(data, *, api_slope=None):
    """Rank a complete market. Passing the API slope prices a plan at its effective costs."""
    df = data.copy().reset_index(drop=True)
    if api_slope is None:
        cost, pareto, expected, residual, value, rank = (
            "Cost",
            "Pareto",
            "Expected Score",
            "Score Above Expected",
            "Value",
            "Rank",
        )
        fit, share = fit_budget_frontier(df.Cost, df.Score)
        df["Budget Share"] = share
        df[pareto] = compute_pareto_mask(df.Cost, df.Score)
    else:
        cost, pareto, expected, residual, value, rank = (
            "Sub_Cost",
            "Sub_Pareto",
            "Sub_Expected_Score",
            "Sub_SAE",
            "Sub_Value",
            "Sub_Rank",
        )
        if not np.isfinite(df.Sub_Cost).all() or (df.Sub_Cost <= 0).any():
            raise ValueError("Invalid effective price")
        df[pareto] = compute_pareto_mask(df.Sub_Cost, df.Score)
        # Only the height of the plan line is centered on its own efficient
        # settings. The slope always comes from the full API calibration.
        efficient = df.loc[df[pareto]]
        intercept = (efficient.Score - api_slope * np.log2(efficient.Sub_Cost)).mean()
        fit = BudgetFit(intercept, api_slope)

    df[expected] = fit.predict(df[cost])
    df[value] = df.Score - fit.slope * np.log2(df[cost])
    df[residual] = df.Score - df[expected]
    df["Score per Doubling"] = fit.slope
    df[rank] = df[value].rank(method="min", ascending=False).astype(int)
    ranked = df.sort_values([rank, "Score", "Model", "Effort"], ascending=[True, False, True, True])
    return ranked.reset_index(drop=True), fit


def rank_efforts(ranked):
    """Compare efforts using the same price tradeoff as the main table."""
    df = ranked[ranked.duplicated("Model", keep=False)].copy()
    df["Effort Rank"] = df.groupby("Model").Value.rank(method="min", ascending=False).astype(int)
    return df.sort_values(["Model", "Effort Rank"])


def best_value_ranges(ranked: pd.DataFrame, *, subscription: bool = False) -> pd.DataFrame:
    """Find every setting that can be the best value, and the charges for cost at which it is.

    Charge a fixed amount of score for each doubling of cost, and the best value is the setting with
    the most score left. No curve is fitted, so this shows whether the leader depends on the line.
    """
    cost, pareto = ("Sub_Cost", "Sub_Pareto") if subscription else ("Cost", "Pareto")
    rows = ranked[ranked[pareto]].sort_values(cost).drop_duplicates([cost, "Score"])
    doublings, scores = np.log2(rows[cost].to_numpy()), rows["Score"].to_numpy()
    ranges = []
    for i, (model, effort) in enumerate(zip(rows["Model"], rows["Effort"])):
        # It must beat every dearer setting, which needs a high enough charge, and every cheaper one.
        dearer = (scores[i + 1 :] - scores[i]) / (doublings[i + 1 :] - doublings[i])
        cheaper = (scores[i] - scores[:i]) / (doublings[i] - doublings[:i])
        low, high = dearer.max(initial=0.0), cheaper.min(initial=np.inf)
        if high - low > 1e-9:  # collinear settings can tie at a single charge
            ranges.append({"Model": model, "Effort": effort, "From": low, "To": high})
    return pd.DataFrame(ranges)


def _label_efficient(ax: plt.Axes, efficient: pd.DataFrame, cost: str, value: str) -> None:
    """Name each efficient setting up and to its left, where no other setting can sit."""
    points_per_pixel = 72 / ax.figure.dpi
    previous = -np.inf
    for i, (_, r) in enumerate(efficient.sort_values(cost).iterrows()):
        y = ax.transData.transform((r[cost], r["Score"]))[1] * points_per_pixel
        label_y = max(y + 9, previous + 11)
        previous = label_y
        ax.annotate(
            f"{r.Model} ({r.Effort})  {r[value]:+.1f}",
            xy=(r[cost], r["Score"]),
            xytext=(-12, label_y - y),
            textcoords="offset points",
            fontsize=7.8,
            color="#0F172A",
            ha="right",
            va="center",
            zorder=6 - i / 100,  # keep each line behind the labels below it
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.8, "alpha": 0.9},
            arrowprops={"arrowstyle": "-", "color": "#64748B", "lw": 0.75, "shrinkA": 1, "shrinkB": 3},
        )


def save_chart(df: pd.DataFrame, fit: BudgetFit, out_path: Path, *, subscription: bool = False) -> None:
    """Show the same point frontier and ranking used in the workbook."""
    cost = "Sub_Cost" if subscription else "Cost"
    value = "Sub_SAE" if subscription else "Score Above Expected"
    pareto = "Sub_Pareto" if subscription else "Pareto"
    pareto_df = df[df[pareto]].sort_values(cost)
    label = "Subscription ($100/mo)" if subscription else "API"
    x_grid = np.geomspace(df[cost].min() * 0.78, df[cost].max() * 1.32, 200)
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(17.5, max(8.0, 2.2 + 0.18 * len(df))), gridspec_kw={"width_ratios": [1.5, 1.0]}
    )
    fig.patch.set_facecolor("white")

    ax1.plot(x_grid, fit.predict(x_grid), color="#1E293B", linewidth=2.2, label="Fitted frontier")
    ax1.plot(
        pareto_df[cost],
        pareto_df["Score"],
        color="#0F766E",
        linestyle="--",
        drawstyle="steps-post",
        linewidth=1.4,
        alpha=0.85,
        label=f"Pareto ({len(pareto_df)} settings)",
    )

    for pgrp, col in GROUP_COLORS.items():
        group = df[df["PGrp"] == pgrp]
        if group.empty:
            continue
        ax1.scatter(
            group[cost], group["Score"], c=col, s=55, edgecolors="white", linewidth=0.8, zorder=4, label=pgrp
        )
    if not subscription:
        ax1.axvspan(BUDGET_LOW, BUDGET_HIGH, color="#0F766E", alpha=0.05, label="Fit range")

    ax1.set_xscale("log")
    # Leave room on the left for the cheapest setting's label.
    ax1.set_xlim(x_grid[0] / (x_grid[-1] / x_grid[0]) ** 0.47, x_grid[-1] * 1.12)
    ax1.set_ylim(df.Score.min() - 10, df.Score.max() + 25)
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"${v:g}" if v >= x_grid[0] / 3 else ""))
    ax1.set_xlabel(
        "Effective cost per task (USD, log scale)" if subscription else "Mean cost per task (USD, log scale)",
        fontsize=11,
        fontweight="bold",
    )
    ax1.set_ylabel("AA quality (cohort mean = 100)", fontsize=11, fontweight="bold")
    ax1.set_title(
        f"{label} value • {len(df)} settings • {df.Snapshot.iloc[0]}",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax1.grid(True, which="major", linestyle=":", alpha=0.55)
    ax1.legend(loc="lower right", fontsize=8.5, framealpha=0.95)

    ranked = df.sort_values(value, ascending=False).iloc[::-1]
    labels = [f"{r.Model} ({r.Effort})" for _, r in ranked.iterrows()]
    vals = ranked[value].to_numpy()
    y_pos = np.arange(len(ranked))
    bars = ax2.barh(y_pos, vals, color=np.where(vals >= 0, "#0D9488", "#E11D48"), height=0.65)
    ax2.bar_label(bars, labels=[f"{v:+.1f}" for v in vals], padding=4, fontsize=7.7)
    ax2.axvline(0, color="#1E293B", linewidth=1.1)
    ax2.set_yticks(y_pos, labels, fontsize=7.8)
    ax2.set_ylim(-0.8, len(ranked) - 0.2)
    pad = max(np.ptp(vals) * 0.18, 0.02)
    ax2.set_xlim(min(0, vals.min()) - pad, max(0, vals.max()) + pad)
    ax2.set_xlabel("Quality points above or below the fitted line", fontsize=10.5, fontweight="bold")
    ax2.set_title("Value ranking • points vs. fit", fontsize=11, fontweight="bold", pad=10)
    ax2.grid(True, axis="x", linestyle=":", alpha=0.55)
    plt.tight_layout()
    _label_efficient(ax1, pareto_df, cost, value)
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def write_formatted_workbook(path: Path, sheets: dict[str, pd.DataFrame]) -> None:
    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(bold=True, color="FFFFFF")
    signed = "+0.00;-0.00;0.00"
    num_formats = {
        "Rank_Shift_vs_API": "+0;-0;0",
        "Subsidy_Multiplier": '0.0"x"',
        **{f"Sub_Mult_{t}": '0.0"x"' for t in [20, 100, 200]},
        "Weight": "0.00%",
        "Budget Share": "0.00%",
        "Average Score": "0.000",
        "Average Cost": "$0.00000",
        "Cost": "$0.0000",
        "Value": "0.00",
        "Sub_Value": "0.00",
        "Sub_Cost": "$0.0000",
        **{
            col: "#,##0.00" for col in ("Score", "Expected Score", "Sub_Expected_Score", "Score per Doubling")
        },
        **{
            col: signed
            for col in (
                "Score Above Expected",
                "Mean_SAE",
                "Median_SAE",
                "Max_SAE",
                "Min_SAE",
                "Sub_SAE",
                "SAE_20",
                "SAE_100",
                "SAE_200",
                "API_Mean_SAE",
                "Sub_Mean_SAE",
                "Sub_Median_SAE",
                "Sub_Max_SAE",
            )
        },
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
                    max((len(str(v)) for v in frame[col_name].dropna()), default=0),
                )
                ws.column_dimensions[col_letter].width = min(max_len + 4, 42)


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    data, refs = load_dataset()
    ranked, fit = rank_settings(data)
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
        API_RANKING_PATH,
        {
            "Ranking": ranked[cols],
            "Pareto Frontier": leaders,
            "Calibration": calibration,
            "Benchmark Weights": refs,
            "Efforts": settings[["Effort Rank", *cols]],
            "Best Value Ranges": best_value_ranges(ranked),
            "AA Inputs": load_snapshot(),
        },
    )
    save_chart(ranked, fit, API_RANKING_PATH.with_suffix(".png"))
    print(f"{len(ranked)} API settings, {len(leaders)} efficient, {fit.slope:.5f} points per doubling")
    print(ranked[cols[:7]].head().round(4).to_string(index=False))


if __name__ == "__main__":
    main()
