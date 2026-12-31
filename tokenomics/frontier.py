"""Pareto membership and continuous log-budget calibration."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike


def compute_pareto_mask(costs: ArrayLike, scores: ArrayLike) -> np.ndarray:
    """Keep identical efficient points. A cheaper equal score or higher same-price score wins."""
    c_arr = np.asarray(costs, dtype=float)
    s_arr = np.asarray(scores, dtype=float)
    if (
        c_arr.ndim != 1
        or c_arr.shape != s_arr.shape
        or not np.isfinite([c_arr, s_arr]).all()
        or np.any(c_arr <= 0)
    ):
        raise ValueError("Expected matching finite vectors with positive costs")
    order = np.lexsort((-s_arr, c_arr))
    mask = np.zeros(len(c_arr), dtype=bool)
    best_score = -np.inf
    best_cost = np.inf
    for idx in order:
        if s_arr[idx] > best_score or (s_arr[idx] == best_score and c_arr[idx] == best_cost):
            best_cost = c_arr[idx]
            mask[idx] = True
            best_score = s_arr[idx]
    return mask


HOURLY_RANGE = (1.0, 100.0)
BUDGET_LOW = 0.10
BUDGET_HIGH = 10.0


@dataclass(frozen=True)
class BudgetFit:
    intercept: float
    slope: float  # points per doubling

    def predict(self, costs):
        return self.intercept + self.slope * np.log2(costs)


def fit_budget_frontier(
    costs: ArrayLike, scores: ArrayLike, low: float = BUDGET_LOW, high: float = BUDGET_HIGH
) -> tuple[BudgetFit, np.ndarray]:
    """Fit the affordable quality staircase uniformly over log2 budget.

    Return the fitted line and the fraction of log budgets served by each
    input. Exact ties split an interval. Budgets with no option are skipped.
    """
    c, q = np.asarray(costs, float), np.asarray(scores, float)
    if c.ndim != 1 or not c.size or c.shape != q.shape or not np.isfinite([c, q]).all():
        raise ValueError("Supply equally sized, finite cost and score vectors")
    if np.any(c <= 0) or not 0 < low < high or not np.isfinite(high):
        raise ValueError("Costs and budget limits must be positive and ordered")
    low = max(low, c.min())
    if low >= high:
        raise ValueError("No affordable setting over a positive-width budget interval")

    # For each distinct efficient price, the best score is constant up to
    # the next efficient price. Clip the interval, not the list of settings.
    efficient = compute_pareto_mask(c, q)
    prices, inverse, counts = np.unique(c[efficient], return_inverse=True, return_counts=True)
    a, b = np.log2([low, high])
    edges = np.clip(np.log2(np.append(prices, high)), a, b)
    width = np.diff(edges)
    centers = (edges[:-1] + edges[1:]) / 2
    share = np.zeros_like(c)
    share[efficient] = (width / ((b - a) * counts))[inverse]

    # The midpoint integrates x*y exactly on constant steps. Use the variance
    # of the continuous budget interval, including variance within each step.
    mean_x = (a + b) / 2
    mean_y = np.dot(share, q)
    covariance = np.dot(share[efficient] * (q[efficient] - mean_y), centers[inverse] - mean_x)
    slope = covariance * 12 / (b - a) ** 2
    return BudgetFit(mean_y - slope * mean_x, slope), share
