"""Historical December 28 Arena analysis for reproducibility and regression tests only."""

from collections.abc import Callable
from pathlib import Path

import numpy as np
import pandas as pd

from research.arena import (
    KEYS,
    calibrate,
    read_measurements,
    scale_efforts,
)
from research.curve_fits import (
    AkaikeFrontier,
    FrontierFit,
    fit_semilog,
)
from tokenomics.frontier import compute_pareto_mask
from tokenomics.subscriptions import match_subsidy

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "historical" / "Artificial Analysis Benchmark by Benchmark.xlsx"
RELEASES_PATH = ROOT / "data" / "historical" / "model_releases.csv"
CALIBRATION_PATH = ROOT / "data" / "historical" / "arena_calibration.csv"
SUBSIDY_PATH = DATA_PATH.with_name("subsidies.csv")
TIERS = (20, 100, 200)
OUTPUT_DIR = ROOT / "outputs" / "historical"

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
    profiles = pd.read_csv(ROOT / "data" / "historical" / "aa_efforts.csv")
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


def fit_tier(df_sub: pd.DataFrame, rules: pd.DataFrame, tier: int) -> tuple[pd.DataFrame, FrontierFit]:
    """Apply each subsidy once, then refit to this tier's efficient settings."""
    df = df_sub.copy()
    df["Subsidy_Multiplier"] = [float(match_subsidy(m, rules)[f"Sub_Mult_{tier}"]) for m in df.Model]
    df["Sub_Cost"] = df["Cost"] / df.Subsidy_Multiplier
    ranked, fit = rank_settings(df, subscription=True)
    ranked["Rank_Shift_vs_API"] = ranked.API_Rank - ranked.Sub_Rank
    return ranked, fit
