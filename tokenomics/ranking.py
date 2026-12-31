"""Value, rank and sensitivity calculations for API and plan prices."""

from typing import NamedTuple

import numpy as np
import pandas as pd

from .config import PROVIDER_COLORS
from .frontier import BUDGET_HIGH, BUDGET_LOW, BudgetFit, compute_pareto_mask, fit_budget_frontier
from .snapshot import load_snapshot, score_snapshot


class RankingColumns(NamedTuple):
    cost: str
    pareto: str
    expected: str
    residual: str
    value: str
    rank: str


API = RankingColumns("Cost", "Pareto", "Expected Score", "Score Above Expected", "Value", "Rank")
PLAN = RankingColumns("Sub_Cost", "Sub_Pareto", "Sub_Expected_Score", "Sub_SAE", "Sub_Value", "Sub_Rank")


def load_dataset(snapshot: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    data, references = score_snapshot(load_snapshot() if snapshot is None else snapshot)
    data["PGrp"] = data.Provider.where(data.Provider.isin(PROVIDER_COLORS), "Other")
    return data, references


def rank_settings(
    data: pd.DataFrame,
    *,
    api_slope: float | None = None,
    budget: tuple[float, float] = (BUDGET_LOW, BUDGET_HIGH),
) -> tuple[pd.DataFrame, BudgetFit]:
    """Rank a complete market. Passing the API slope prices a plan at its effective costs."""
    columns = API if api_slope is None else PLAN
    cost, pareto, expected, residual, value, rank = columns
    required = {"Model", "Effort", "Score", cost}
    if missing := required - set(data):
        raise ValueError(f"Missing market fields: {sorted(missing)}")
    if data.empty or data[list(required)].isna().any().any():
        raise ValueError("Supply complete settings for a nonempty market")
    df = data.copy().reset_index(drop=True)
    if api_slope is None:
        fit, share = fit_budget_frontier(df.Cost, df.Score, *budget)
        df["Budget Share"] = share
        df[pareto] = compute_pareto_mask(df.Cost, df.Score)
    else:
        if not np.isfinite(api_slope) or api_slope < 0:
            raise ValueError("Expected a finite nonnegative API slope")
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


def rank_efforts(ranked: pd.DataFrame) -> pd.DataFrame:
    """Compare efforts using the same price tradeoff as the main table."""
    df = ranked[ranked.duplicated("Model", keep=False)].copy()
    df["Effort Rank"] = df.groupby("Model").Value.rank(method="min", ascending=False).astype(int)
    return df.sort_values(["Model", "Effort Rank"])


def best_value_ranges(ranked: pd.DataFrame, *, subscription: bool = False) -> pd.DataFrame:
    """Find every setting that can be the best value, and the charges for cost at which it is.

    Charge a fixed amount of score for each doubling of cost, and the best value is the setting with
    the most score left. No curve is fitted, so this shows whether the leader depends on the line.
    """
    columns = PLAN if subscription else API
    cost, pareto = columns.cost, columns.pareto
    efficient = ranked.loc[ranked[pareto]].sort_values(cost, kind="stable")
    rows = efficient.drop_duplicates([cost, "Score"])
    doublings, scores = np.log2(rows[cost].to_numpy()), rows["Score"].to_numpy()
    ranges = []
    for i, price in enumerate(rows[cost]):
        # It must beat every dearer setting, which needs a high enough charge, and every cheaper one.
        dearer = (scores[i + 1 :] - scores[i]) / (doublings[i + 1 :] - doublings[i])
        cheaper = (scores[i] - scores[:i]) / (doublings[i] - doublings[:i])
        low, high = dearer.max(initial=0.0), cheaper.min(initial=np.inf)
        # Keep exact point ties. Collapse only roundoff-sized negative gaps.
        if low <= high or np.isclose(low, high, rtol=1e-13, atol=1e-14):
            high = max(low, high)
            # All efficient settings at this price share the same score.
            for row in efficient.loc[efficient[cost] == price].itertuples():
                ranges.append({"Model": row.Model, "Effort": row.Effort, "From": low, "To": high})
    # Zero price penalty makes all maximum-score settings co-winners,
    # including those dominated only by a cheaper, equally good setting.
    for row in ranked.loc[~ranked[pareto] & ranked.Score.eq(ranked.Score.max())].itertuples():
        ranges.append({"Model": row.Model, "Effort": row.Effort, "From": 0.0, "To": 0.0})
    return pd.DataFrame(ranges)
