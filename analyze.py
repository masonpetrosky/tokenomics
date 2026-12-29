"""Rank recent settings by Agent Arena points above the API cost frontier."""

from collections.abc import Callable
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import ticker
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from sklearn.model_selection import KFold

from arena import (
    KEYS,
    calibrate,
    calibration_pairs,
    check_extrapolation,
    read_measurements,
    scale_efforts,
)
from frontier import (
    AkaikeFrontier,
    FrontierFit,
    compute_aicc,
    compute_pareto_mask,
    fit_akaike_frontier,
    fit_boxcox,
    fit_s_curve,
    fit_saturating,
    fit_semilog,
    fit_shifted_log,
)

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "Artificial Analysis Benchmark by Benchmark.xlsx"
RELEASES_PATH = ROOT / "data" / "model_releases.csv"
CALIBRATION_PATH = ROOT / "data" / "arena_calibration.csv"
OUTPUT_DIR = ROOT / "outputs"

# Anchor the age limit to the snapshot so rebuilding later changes nothing.
RESULTS_DATE = pd.Timestamp("2026-12-28")
AGE_LIMIT_MONTHS = 3
API_RANKING_PATH = OUTPUT_DIR / "arena_score_vs_cost_ranking.xlsx"

SETTING_PATTERN = r"^(?P<Model>.+) \((?P<Effort>[^()]+)\)$"

# Providers with subscription multiples and their own color. All others are grouped as Other.
PROVIDER_COLORS = {
    "Anthropic": "#D95F02",
    "Google": "#1B78D0",
    "OpenAI": "#1B9E77",
    "Muse": "#7570B3",
}
GROUP_COLORS = {**PROVIDER_COLORS, "Other": "#64748B"}


def _read_benchmarks(path: Path, sheet: str) -> pd.DataFrame:
    """Read one raw sheet, leaving out the average and weight rows under the settings."""
    raw = pd.read_excel(path, sheet_name=sheet).set_index("Model")
    names = raw.index.to_series().astype(str)
    raw = raw[names.str.match(SETTING_PATTERN).to_numpy()].astype(float)
    if raw.empty or not raw.index.is_unique or raw.isna().any(axis=None):
        raise ValueError(f"{sheet}: every setting needs one row with a value for every benchmark")
    return raw


def within_age_limit(models: pd.Series, as_of: pd.Timestamp = RESULTS_DATE) -> pd.Series:
    """Mark the models that were less than AGE_LIMIT_MONTHS old on the given date."""
    released = pd.read_csv(RELEASES_PATH, index_col="Model", parse_dates=["Released"])["Released"]
    undated = sorted(set(models) - set(released.index))
    if undated:
        raise ValueError(f"{RELEASES_PATH.name} needs a release date for {', '.join(undated)}")
    dates = models.map(released)
    return (dates > as_of - pd.DateOffset(months=AGE_LIMIT_MONTHS)) & (dates <= as_of)


def dominated_settings(scores: pd.DataFrame, costs: pd.DataFrame) -> pd.Series:
    """Mark each setting that another one matches or beats on every benchmark for no more money.

    It must also be strictly better somewhere, so identical settings both stay. Only raw scores and
    total costs are compared, so the averages and weights can't influence which settings go.
    """
    columns = scores.assign(**{"Total Cost": -costs.sum(axis=1)}).to_numpy()  # higher is better in all
    as_good = (columns[:, None] >= columns).all(axis=2)  # row setting against column setting
    better = (columns[:, None] > columns).any(axis=2)
    return pd.Series((as_good & better).any(axis=0), index=scores.index)


def load_benchmarks(
    path: Path = DATA_PATH, *, include_all: bool = False
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return raw scores and total run costs, both indexed by 'Model (effort)'.

    By default return the reference set for the AA averages and weights. Arena coverage
    uses all recent rows, even those dominated on the AA benchmarks.
    """
    scores, costs = _read_benchmarks(path, "Score"), _read_benchmarks(path, "Total Cost")
    if not (scores.index.equals(costs.index) and scores.columns.equals(costs.columns)):
        raise ValueError("Score and Total Cost must list the same settings and benchmarks in the same order")
    if (costs <= 0).any(axis=None):
        raise ValueError("Run costs must be positive")
    if not include_all:
        recent = within_age_limit(scores.index.str.extract(SETTING_PATTERN)["Model"]).to_numpy()
        scores, costs = scores[recent], costs[recent]
        kept = ~dominated_settings(scores, costs)
        scores, costs = scores[kept], costs[kept]
    return scores, costs


def benchmark_weights(costs: pd.DataFrame) -> pd.Series:
    """Weight each benchmark by its share of the average cost to run all of them."""
    return costs.mean() / costs.mean().sum()


def effort_features(path: Path = DATA_PATH) -> pd.DataFrame:
    """Keep AA run cost and composite for comparison. Check the HLE input against the AA profiles."""
    scores, costs = load_benchmarks(path, include_all=True)
    if "HLE-Diamond" not in scores:
        raise ValueError("The AA score sheet needs HLE-Diamond in percentage points")
    df = scores.index.str.extract(SETTING_PATTERN)
    recent = within_age_limit(df.Model).to_numpy()
    scores, costs = scores[recent], costs[recent]
    df = df[recent].reset_index(drop=True)
    reference = ~dominated_settings(scores, costs)
    composite = (scores / scores[reference].mean()) @ benchmark_weights(costs[reference])
    df["Provider"] = df.Model.map(get_provider)
    df["PGrp"] = df.Provider.where(df.Provider.isin(PROVIDER_COLORS), "Other")
    df["AA Cost"] = costs.sum(axis=1).to_numpy()
    df["AA Composite"] = composite.to_numpy()
    df["HLE-Diamond"] = scores["HLE-Diamond"].to_numpy()
    return df


def load_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Separate the ranked cohort from additional matched efforts used for calibration."""
    features = effort_features()
    observations = read_measurements(RESULTS_DATE)
    recent = observations[within_age_limit(observations.Model)]
    extra = read_measurements(RESULTS_DATE, CALIBRATION_PATH)
    if extra.Model.isin(features.Model).any():
        raise ValueError("Calibration-only models must be distinct from the ranked cohort")
    profiles = pd.read_csv(ROOT / "data" / "aa_efforts.csv")
    if profiles["AA setting ID"].isna().any() or not profiles["AA setting ID"].is_unique:
        raise ValueError("Each setting needs a unique AA setting ID")
    features = features.merge(profiles, on=[*KEYS, "HLE-Diamond"], how="left", validate="1:1")
    extra = extra.merge(profiles, on=KEYS, how="left", validate="1:1")
    if features["Output Tokens"].isna().any() or extra["Output Tokens"].isna().any():
        raise ValueError("Missing matching AA profile or inconsistent HLE-Diamond score")
    return features, recent, extra


def estimate_settings(features: pd.DataFrame, recent: pd.DataFrame, extra: pd.DataFrame) -> pd.DataFrame:
    measured = features.merge(recent, on=KEYS, validate="1:1")
    if len(measured) != len(recent):
        raise ValueError("Every recent Arena measurement needs an exact model and effort in the AA workbook")
    return scale_efforts(features, recent, calibrate(measured, extra))


def load_dataset() -> pd.DataFrame:
    return estimate_settings(*load_inputs())


def measured_only(df: pd.DataFrame) -> pd.DataFrame:
    """Select direct Arena observations before fitting the measured-only frontier."""
    return df[(df.Source == "Measured") & (df["Cost Source"] == "Measured")].copy()


def get_provider(model_name: str) -> str:
    if model_name.startswith("Claude"):
        return "Anthropic"
    if model_name.startswith("GPT"):
        return "OpenAI"
    if model_name.startswith("Gemini"):
        return "Google"
    if model_name.startswith("Grok"):
        return "xAI"
    if model_name.startswith("Muse"):
        return "Muse"
    if model_name.startswith("GLM"):
        return "GLM"
    if model_name.startswith("DeepSeek"):
        return "DeepSeek"
    return "Other"


def rank_settings(
    data: pd.DataFrame, *, subscription: bool = False, fit_curve: Callable = fit_semilog
) -> tuple[pd.DataFrame, FrontierFit | AkaikeFrontier]:
    """Use the same unrounded costs and scores for membership, fit and value.

    Every price uses a log line, which charges the same number of Arena points for
    each doubling of cost. Other curves are for diagnostics only.
    """
    df = data.copy()
    if subscription:
        cost, pareto, expected, value, rank = (
            "Sub_Cost",
            "Sub_Pareto",
            "Sub_Expected_Score",
            "Sub_SAE",
            "Sub_Rank",
        )
    else:
        cost, pareto, expected, value, rank = (
            "Cost",
            "Pareto",
            "Expected Score",
            "Score Above Expected",
            "Rank",
        )

    df[pareto] = compute_pareto_mask(df[cost].to_numpy(), df["Score"].to_numpy())
    efficient = df[df[pareto]].sort_values(cost).drop_duplicates([cost, "Score"])
    fit = fit_curve(efficient[cost].to_numpy(), efficient["Score"].to_numpy())
    df[expected] = fit.predict(df[cost].to_numpy())
    df[value] = df["Score"] - df[expected]
    ranked = df.sort_values(value, ascending=False, kind="stable").reset_index(drop=True)
    ranked[rank] = ranked.index + 1
    return ranked, fit


def rank_efforts(data: pd.DataFrame) -> pd.DataFrame:
    """Rank each model's efforts by score above a log line through that model's settings alone.

    The line uses every setting, not only the efficient ones, because a model has few to spare.
    Dividing all of a model's costs by one subsidy moves its line sideways and leaves the values
    unchanged, so the ranking holds at subscription prices too.
    """
    groups = []
    for model, group in data.groupby("Model", sort=False):
        if len(group) < 3:
            continue  # a line fits one or two settings exactly, so there is nothing to rank
        fit = fit_semilog(group["Cost"].to_numpy(), group["Score"].to_numpy())
        if fit.params[1] <= 0:
            raise ValueError(f"{model}: score must rise with cost to rank its efforts against a line")
        expected = fit.predict(group["Cost"].to_numpy())
        # A single anchor puts all of its estimates exactly on one line in log cost.
        # Remove floating-point noise so it cannot break structural ties.
        residual = group["Score"] - expected
        group = group.assign(
            **{
                "Expected Score": expected,
                "Score Above Expected": residual.mask(residual.abs() < 1e-9, 0.0),
                "Score per Doubling": fit.params[1] * np.log(2),
            }
        ).sort_values("Score Above Expected", ascending=False, kind="stable")
        group["Effort Rank"] = group["Score Above Expected"].rank(method="min", ascending=False).astype(int)
        groups.append(group)
    return pd.concat(groups, ignore_index=True)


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


def unseen_model_error(ranked: pd.DataFrame, fit_curve: Callable, *, subscription: bool = False) -> float:
    """Remove each efficient model in turn, refit, and return the typical miss on its efficient settings."""
    cost, pareto = ("Sub_Cost", "Sub_Pareto") if subscription else ("Cost", "Pareto")
    misses = []
    for model, held_out in ranked[ranked[pareto]].groupby("Model"):
        others = ranked[ranked["Model"] != model]
        _, fit = rank_settings(others, subscription=subscription, fit_curve=fit_curve)
        misses.extend(held_out["Score"] - fit.predict(held_out[cost].to_numpy()))
    return float(np.sqrt(np.mean(np.square(misses))))


def evaluate_point_frontier_diagnostics(df: pd.DataFrame, fit: FrontierFit) -> None:
    """Compare candidate functional forms on the point-estimate Pareto frontier (unrounded)."""
    pareto_df = df[df["Pareto"]].sort_values("Cost").copy()
    x = pareto_df["Cost"].values
    lx = np.log(x)
    y = pareto_df["Score"].values
    n = len(y)
    tss = float(np.sum((y - y.mean()) ** 2))

    average = fit_akaike_frontier(x, y)
    diag_rows = []
    for cand in [*average.candidates, fit_saturating(x, y)]:
        diag_rows.append(
            {
                "Model": f"{cand.name}: {cand.equation}",
                "k_reg": cand.k_reg,
                "Monotone": "Yes",
                "R2": cand.r2,
                "AdjR2": cand.adj_r2,
                "RMSE": cand.rmse,
                "MAE": cand.mae,
                "AICc": cand.aicc,
            }
        )

    for name, k_reg, yh, mono in [
        ("Log-Quadratic: poly2(ln C)", 3, np.polyval(np.polyfit(lx, y, 2), lx), "No"),
        ("Log-Cubic: poly3(ln C)", 4, np.polyval(np.polyfit(lx, y, 3), lx), "No"),
        ("Linear: a + b·C", 2, np.polyval(np.polyfit(x, y, 1), x), "Yes"),
    ]:
        rss = float(np.sum((y - yh) ** 2))
        r2 = 1.0 - rss / tss
        adj_r2 = 1.0 - (1.0 - r2) * (n - 1) / (n - k_reg)
        _, aicc = compute_aicc(rss, n, k_reg)
        diag_rows.append(
            {
                "Model": name,
                "k_reg": k_reg,
                "Monotone": mono,
                "R2": r2,
                "AdjR2": adj_r2,
                "RMSE": float(np.sqrt(rss / n)),
                "MAE": float(np.mean(np.abs(y - yh))),
                "AICc": aicc,
            }
        )

    diag_df = pd.DataFrame(diag_rows).sort_values("AICc").reset_index(drop=True)

    # Leave-One-Out CV RMSE across the increasing candidates + their Akaike average
    kf = KFold(n_splits=n)
    cv_err = {
        "Semi-Log": [],
        "Box-Cox": [],
        "Shifted-Log": [],
        "S-Curve": [],
        "Saturating": [],
        "AICc-Avg": [],
        "Log-Quad": [],
    }
    for tr, te in kf.split(x):
        cv_err["Semi-Log"].extend((y[te] - fit_semilog(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["Box-Cox"].extend((y[te] - fit_boxcox(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["Shifted-Log"].extend((y[te] - fit_shifted_log(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["S-Curve"].extend((y[te] - fit_s_curve(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["Saturating"].extend((y[te] - fit_saturating(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["AICc-Avg"].extend((y[te] - fit_akaike_frontier(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["Log-Quad"].extend((y[te] - np.polyval(np.polyfit(lx[tr], y[tr], 2), lx[te])) ** 2)

    print(f"=== Candidate Functional Forms on Point-Estimate Pareto Frontier (n = {n}) ===")
    print(diag_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\nLeave-One-Out CV RMSE (Frontier):")
    for k, v in cv_err.items():
        print(f"  {k:12s}: {np.sqrt(np.mean(v)):.4f}")
    print("\nTypical miss on unseen models, leaving out one whole model at a time:")
    for k, fit_curve in {
        "Semi-Log": fit_semilog,
        "Box-Cox": fit_boxcox,
        "Shifted-Log": fit_shifted_log,
        "S-Curve": fit_s_curve,
        "Saturating": fit_saturating,
        "AICc-Avg": fit_akaike_frontier,
    }.items():
        print(f"  {k:12s}: {unseen_model_error(df, fit_curve):.4f}")
    print(
        f"\nNot used for ranking: {average.summary_label} "
        f"(R2 = {average.r2:.4f}, RMSE = {average.rmse:.4f}, MAE = {average.mae:.4f})"
    )
    print(f"Used for ranking: {fit.name}, {fit.equation} (R2 = {fit.r2:.4f}, RMSE = {fit.rmse:.4f})\n")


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


def save_chart(df: pd.DataFrame, fit: FrontierFit, out_path: Path, *, subscription: bool = False) -> None:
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
        linewidth=1.4,
        alpha=0.85,
        label=f"Pareto ({len(pareto_df)} settings)",
    )

    for pgrp, col in GROUP_COLORS.items():
        group = df[df["PGrp"] == pgrp]
        if group.empty:
            continue
        for measured, part in group.groupby(group.Source == "Measured", sort=False):
            ax1.scatter(
                part[cost],
                part["Score"],
                c=col,
                s=65,
                marker="D" if measured else "o",
                edgecolors="white",
                linewidth=0.8,
                zorder=4,
            )
        ax1.plot([], [], color=col, linewidth=3, label=pgrp)
    for marker, name in [("D", "Measured"), ("o", "Estimated")]:
        ax1.plot([], [], color="#475569", linestyle="none", marker=marker, label=name)

    ax1.set_xscale("log")
    # Leave room on the left for the cheapest setting's label.
    ax1.set_xlim(x_grid[0] / (x_grid[-1] / x_grid[0]) ** 0.47, x_grid[-1] * 1.12)
    ax1.set_ylim(df.Score.min() - 35, df.Score.max() + 60)
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"${v:g}" if v >= x_grid[0] / 3 else ""))
    ax1.set_xlabel(
        "Effective cost per task (USD, log scale)"
        if subscription
        else "Median cost per task (USD, log scale)",
        fontsize=11,
        fontweight="bold",
    )
    ax1.set_ylabel("Agent Arena Index", fontsize=11, fontweight="bold")
    ax1.set_title(
        f"{label} value • {len(df)} settings • {RESULTS_DATE:%b %d, %Y}",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax1.grid(True, which="major", linestyle=":", alpha=0.55)
    ax1.legend(loc="lower right", fontsize=8.5, framealpha=0.95)

    ranked = df.sort_values(value, ascending=False).iloc[::-1]
    labels = [
        f"{r.Model} ({r.Effort})" + (" ◆" if r.Source == "Measured" else "") for _, r in ranked.iterrows()
    ]
    vals = ranked[value].to_numpy()
    y_pos = np.arange(len(ranked))
    bars = ax2.barh(y_pos, vals, color=np.where(vals >= 0, "#0D9488", "#E11D48"), height=0.65)
    ax2.bar_label(bars, labels=[f"{v:+.1f}" for v in vals], padding=4, fontsize=7.7)
    ax2.axvline(0, color="#1E293B", linewidth=1.1)
    ax2.set_yticks(y_pos, labels, fontsize=7.8)
    ax2.set_ylim(-0.8, len(ranked) - 0.2)
    pad = max(np.ptp(vals) * 0.18, 0.02)
    ax2.set_xlim(min(0, vals.min()) - pad, max(0, vals.max()) + pad)
    ax2.set_xlabel("Arena points above or below the fitted frontier", fontsize=10.5, fontweight="bold")
    ax2.set_title("Value ranking   •   ◆ Measured by Arena", fontsize=11, fontweight="bold", pad=10)
    ax2.grid(True, axis="x", linestyle=":", alpha=0.55)
    plt.tight_layout()
    _label_efficient(ax1, pareto_df, cost, value)
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def write_formatted_workbook(path: Path, sheets: dict[str, pd.DataFrame]) -> None:
    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(bold=True, color="FFFFFF")
    signed = "+0.0;-0.0;0.0"
    num_formats = {
        "Rank_Shift_vs_API": "+0;-0;0",
        "Subsidy_Multiplier": '0.0"x"',
        **{f"Sub_Mult_{t}": '0.0"x"' for t in [20, 100, 200]},
        "Weight": "0.0%",
        "Average Score": "#,##0.0",
        "AA Composite": "0.0000",
        "Output Tokens": "#,##0",
        "Effort Index": "0.0000",
        "HLE-Diamond": '0.0"%"',
        "Measured Score": "#,##0",
        "Predicted Score": "#,##0.0",
        "Score Error": signed,
        "Measured Cost": "$0.00",
        "Cost Error Factor": '0.00"×"',
        "Predicted Cost": "$0.00",
        "AA Cost": "$#,##0.00",
        "Average Cost": "$#,##0.00",
        "Cost": "$0.00#",
        "Sub_Cost": "$0.0000",
        **{col: "#,##0.0" for col in ("Score", "Expected Score", "Sub_Expected_Score", "Score per Doubling")},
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
                        ws[f"{col_letter}{r_idx}"].number_format = fmt
                max_len = max(
                    len(str(col_name)),
                    max((len(str(v)) for v in frame[col_name].dropna()), default=0),
                )
                ws.column_dimensions[col_letter].width = min(max_len + 4, 42)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    features, recent, extra = load_inputs()
    data = estimate_settings(features, recent, extra)
    ranked, fit = rank_settings(data)
    measured, _ = rank_settings(measured_only(data))
    print(f"{len(ranked)} settings from {ranked.Model.nunique()} models")
    calibration = calibrate(measured, extra)
    pairs = calibration_pairs(measured, extra)
    pairs["Effort Index"] = calibration.index(pairs)
    print(ranked.Source.value_counts().to_string(), calibration)
    evaluate_point_frontier_diagnostics(ranked, fit)
    cols = [
        "Rank",
        "Model",
        "Effort",
        "Cost",
        "Score",
        "Expected Score",
        "Score Above Expected",
        "Pareto",
        "Source",
        "Cost Source",
        "Preliminary",
        "Provider",
        "CI Low",
        "CI High",
        "AA Composite",
        "AA Cost",
        "HLE-Diamond",
        "Output Tokens",
        "Effort Index",
    ]
    out = ranked[cols]
    print(out.head(10).round(3).to_string(index=False))
    print("Measured only, with a separate fit:")
    print(measured[cols].head(3).round(3).to_string(index=False))
    print(
        f"\nThe line charges {fit.params[1] * np.log(2):.3f} for each doubling of cost. Best value by charge:"
    )
    print(best_value_ranges(ranked).round(3).to_string(index=False))
    # Models follow the order of their best setting in the overall ranking.
    efforts = rank_efforts(ranked)[
        [
            "Model",
            "Effort Rank",
            "Effort",
            "Cost",
            "Score",
            "Expected Score",
            "Score Above Expected",
            "Score per Doubling",
            "Source",
            "Cost Source",
            "Preliminary",
        ]
    ]
    print("\nBest effort for each model, against a line through that model alone:")
    print(efforts[efforts["Effort Rank"] == 1].round(3).to_string(index=False))
    providers = (
        ranked.groupby("Provider")["Score Above Expected"]
        .agg(Configs="count", Mean_SAE="mean", Median_SAE="median", Max_SAE="max", Min_SAE="min")
        .sort_values("Mean_SAE", ascending=False)
        .reset_index()
    )
    scores, costs = load_benchmarks()
    benchmarks = pd.DataFrame(
        {"Average Score": scores.mean(), "Average Cost": costs.mean(), "Weight": benchmark_weights(costs)}
    ).rename_axis("Benchmark")
    write_formatted_workbook(
        API_RANKING_PATH,
        {
            "Ranking": out,
            "Measured Only": measured[cols],
            "Pareto Frontier": out[out.Pareto].sort_values("Cost"),
            "Effort by Model": efforts,
            "Provider Summary": providers,
            "Extrapolation Check": check_extrapolation(measured, extra),
            "Effort Calibration": pairs,
            "Benchmark Weights": benchmarks.sort_values("Weight", ascending=False).reset_index(),
            "Arena Inputs": read_measurements(RESULTS_DATE),
        },
    )
    save_chart(ranked, fit, API_RANKING_PATH.with_suffix(".png"))


if __name__ == "__main__":
    main()
