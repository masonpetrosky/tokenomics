"""Budget-weighted quality curve and comparison fits for frontier research.

Production uses fit_budget_frontier. The remaining model families support
historical comparisons and are independent of the current ranking.

The other curves are kept only as comparisons. The first levels off:

  L * C / (C + h)       (Saturating)

It starts at zero and passes half of the ceiling L at cost h.

The second is an average of four curves. It evaluates four strictly increasing families
by global least squares and combines them using small-sample corrected Akaike weights
(AICc, counting sigma^2 per Burnham & Anderson 2002):

  1. Semi-Log (k_reg = 2):       a + b * ln(C),                 b > 0
  2. Box-Cox Power (k_reg = 3):  a + b * (C^p - 1) / p,         b > 0, p in [0.0, 0.25]
     - p > 0: Power Law          a0 + b0 * C^p
     - p -> 0: Semi-Log limit    a + b * ln(C) (p >= 0 avoids left-tail plunge as C -> 0)
  3. Shifted Log (k_reg = 3):    a + b * ln(C + s),             b > 0, 0 < s <= s_hi
  4. S-curve (k_reg = 4):        a + b / (1 + (h / C)^g),       b > 0, g in [0.3, 6.0]
     - rises from a floor a to a ceiling a + b, passing halfway at cost h

The alternative curves are diagnostic only.
"""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares, minimize_scalar
from scipy.special import expit

BOXCOX_P_BOUNDS: tuple[float, float] = (0.0, 0.25)
SHIFTED_LOG_S_MEDIAN_CAP: float = 0.5
S_CURVE_SLOPE_BOUNDS: tuple[float, float] = (0.3, 6.0)
# Let the halfway cost fall up to e^3 (about 20 times) outside the observed costs.
HALFWAY_LOG_COST_MARGIN: float = 3.0


@dataclass
class FrontierFit:
    kind: str  # "semilog" | "power" | "saturating_power" | "shifted_log" | "s_curve" | "saturating"
    name: str
    equation: str
    k_reg: int
    params: tuple[float, ...]
    r2: float
    adj_r2: float
    rmse: float
    mae: float
    aic: float
    aicc: float
    predict: Callable[[np.ndarray], np.ndarray]


@dataclass
class AkaikeFrontier:
    """Akaike-weighted convex combination of increasing frontier fits."""

    candidates: list[FrontierFit]
    weights: np.ndarray  # aligned with candidates, sums to 1
    best: FrontierFit  # minimum-AICc component
    r2: float
    rmse: float
    mae: float
    predict: Callable[[np.ndarray], np.ndarray]

    @property
    def summary_label(self) -> str:
        parts = [f"{c.name} {w * 100:.0f}%" for c, w in zip(self.candidates, self.weights) if w >= 0.01]
        return "AICc Avg (" + ", ".join(parts) + ")"


def compute_pareto_mask(costs: np.ndarray, scores: np.ndarray) -> np.ndarray:
    """Keep identical efficient points. A cheaper equal score or higher same-price score wins."""
    c_arr = np.asarray(costs, dtype=float)
    s_arr = np.asarray(scores, dtype=float)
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


BUDGET_LOW = 0.10
BUDGET_HIGH = 10.0


@dataclass(frozen=True)
class BudgetFit:
    intercept: float
    slope: float  # points per doubling

    def predict(self, costs):
        return self.intercept + self.slope * np.log2(costs)


def fit_budget_frontier(costs, scores, low=BUDGET_LOW, high=BUDGET_HIGH):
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


def compute_aicc(rss: float, n: int, k_reg: int) -> tuple[float, float]:
    """Return (AIC, AICc) for Gaussian OLS/NLS with k = k_reg + 1 (including sigma^2)."""
    k = k_reg + 1
    mse = max(rss / n, 1e-12)
    aic = n * np.log(mse) + 2.0 * k
    if n - k - 1 <= 0:
        return float(aic), float("inf")
    aicc = aic + (2.0 * k * (k + 1.0)) / (n - k - 1.0)
    return float(aic), float(aicc)


def compute_akaike_weights(aiccs: list[float] | np.ndarray) -> np.ndarray:
    """Return normalized Akaike weights exp(-0.5 * delta_AICc) across candidate models."""
    arr = np.asarray(aiccs, dtype=float)
    finite = np.isfinite(arr)
    if not np.any(finite):
        return np.full(len(arr), 1.0 / len(arr))
    min_a = float(np.min(arr[finite]))
    raw = np.where(finite, np.exp(-0.5 * np.clip(arr - min_a, 0.0, 500.0)), 0.0)
    total = float(np.sum(raw))
    if total <= 0.0:
        return np.full(len(arr), 1.0 / len(arr))
    return raw / total


def _ols_from_feature(z: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    """Exact closed-form OLS (a, b, rss) for y ~ a + b*z; returns inf rss if b <= 0."""
    zm = float(np.mean(z))
    ym = float(np.mean(y))
    dz = z - zm
    den = float(np.dot(dz, dz))
    if den <= 1e-18:
        return 0.0, 0.0, float("inf")
    b = float(np.dot(dz, y - ym) / den)
    if b <= 0.0:
        return 0.0, 0.0, float("inf")
    a = ym - b * zm
    resid = y - (a + b * z)
    return a, b, float(np.dot(resid, resid))


def _ols_rss_batch(Z: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Vectorized OLS RSS across rows of Z (shape M x n) with monotonicity check b > 0."""
    ym = float(np.mean(y))
    dy = y - ym
    tss = float(np.dot(dy, dy))
    zm = np.mean(Z, axis=1, keepdims=True)
    dZ = Z - zm
    den = np.sum(dZ * dZ, axis=1)
    num = dZ @ dy
    valid = (den > 1e-18) & (num > 0.0)
    rss = np.full(Z.shape[0], np.inf, dtype=float)
    rss[valid] = np.maximum(tss - (num[valid] ** 2) / den[valid], 0.0)
    return rss


def _make_fit(
    kind: str,
    name: str,
    equation: str,
    k_reg: int,
    params: tuple[float, ...],
    y: np.ndarray,
    y_hat: np.ndarray,
    predict: Callable[[np.ndarray], np.ndarray],
) -> FrontierFit:
    n = len(y)
    tss = float(np.sum((y - np.mean(y)) ** 2))
    resid = y - y_hat
    rss = float(np.dot(resid, resid))
    r2 = 1.0 - rss / tss if tss > 0 else 1.0
    adj_r2 = 1.0 - (1.0 - r2) * (n - 1) / (n - k_reg) if n > k_reg else r2
    rmse = float(np.sqrt(rss / n))
    mae = float(np.mean(np.abs(resid)))
    aic, aicc = compute_aicc(rss, n, k_reg)
    return FrontierFit(
        kind=kind,
        name=name,
        equation=equation,
        k_reg=k_reg,
        params=params,
        r2=r2,
        adj_r2=adj_r2,
        rmse=rmse,
        mae=mae,
        aic=aic,
        aicc=aicc,
        predict=predict,
    )


def fit_semilog(x: np.ndarray, y: np.ndarray) -> FrontierFit:
    lx = np.log(x)
    a, b, _ = _ols_from_feature(lx, y)
    predict = lambda c, a_=a, b_=b: a_ + b_ * np.log(np.asarray(c, dtype=float))
    return _make_fit(
        kind="semilog",
        name="Semi-Log",
        equation=f"{a:.3f} + {b:.3f}·ln(C)",
        k_reg=2,
        params=(a, b),
        y=y,
        y_hat=predict(x),
        predict=predict,
    )


def fit_saturating(x: np.ndarray, y: np.ndarray) -> FrontierFit:
    """Fit ceiling * C / (C + half), which starts at zero and levels off at the ceiling."""
    lx = np.log(x)

    def ceiling_and_rss(mid: float) -> tuple[float, float]:
        z = expit(lx - mid)
        ceiling = float(np.dot(z, y) / np.dot(z, z))
        return ceiling, float(np.sum((y - ceiling * z) ** 2))

    # The ceiling has a closed form, so scan the halfway cost and refine from the best.
    grid = np.linspace(lx.min() - HALFWAY_LOG_COST_MARGIN, lx.max() + HALFWAY_LOG_COST_MARGIN, 151)
    start = grid[int(np.argmin([ceiling_and_rss(m)[1] for m in grid]))]
    step = grid[1] - grid[0]
    res = minimize_scalar(
        lambda m: ceiling_and_rss(m)[1],
        bounds=(max(grid[0], start - step), min(grid[-1], start + step)),
        method="bounded",
        options={"xatol": 1e-10},
    )
    ceiling = ceiling_and_rss(res.x)[0]
    half = float(np.exp(res.x))

    def predict(c: np.ndarray) -> np.ndarray:
        c = np.asarray(c, dtype=float)
        return ceiling * c / (c + half)

    return _make_fit(
        kind="saturating",
        name="Saturating",
        equation=f"{ceiling:.3f}·C / (C + {half:.4g})",
        k_reg=2,
        params=(ceiling, half),
        y=y,
        y_hat=predict(x),
        predict=predict,
    )


def fit_boxcox(
    x: np.ndarray, y: np.ndarray, p_bounds: tuple[float, float] = BOXCOX_P_BOUNDS
) -> FrontierFit:
    lx = np.log(x)

    def feat(c: np.ndarray, p: float) -> np.ndarray:
        if abs(p) < 1e-5:
            return np.log(c)
        return (np.power(c, p) - 1.0) / p

    # Fast vectorized grid search + bounded golden-section refinement
    grid = np.linspace(p_bounds[0], p_bounds[1], 151)
    p_col = grid[:, None]
    near_zero = np.abs(grid) < 1e-5
    Z = np.empty((len(grid), len(x)), dtype=float)
    Z[near_zero] = lx[None, :]
    nz = ~near_zero
    Z[nz] = (np.exp(p_col[nz] * lx[None, :]) - 1.0) / p_col[nz]
    rss_grid = _ols_rss_batch(Z, y)
    p0 = float(grid[int(np.argmin(rss_grid))])
    step = (p_bounds[1] - p_bounds[0]) / 75.0

    def obj(p: float) -> float:
        return _ols_from_feature(feat(x, p), y)[2]

    res = minimize_scalar(
        obj,
        bounds=(max(p_bounds[0], p0 - step), min(p_bounds[1], p0 + step)),
        method="bounded",
    )
    p_opt = float(res.x)
    a, b, _ = _ols_from_feature(feat(x, p_opt), y)

    def predict(c: np.ndarray, a_=a, b_=b, p_=p_opt) -> np.ndarray:
        arr = np.asarray(c, dtype=float)
        return a_ + b_ * feat(arr, p_)

    if p_opt > 0.005:
        a0 = a - b / p_opt
        b0 = b / p_opt
        kind = "power"
        name = "Power Law"
        eq = f"{a0:.3f} + {b0:.3f}·C^{p_opt:.3f}"
        params = (a0, b0, p_opt)
    elif p_opt < -0.005:
        s_max = a - b / p_opt
        b0 = -b / p_opt
        kind = "saturating_power"
        name = "Saturating Power"
        eq = f"{s_max:.3f} - {b0:.3f}·C^{p_opt:.3f}"
        params = (s_max, b0, p_opt)
    else:
        kind = "power"
        name = "Box-Cox Power"
        if abs(p_opt) < 1e-4:
            eq = f"{a:.3f} + {b:.3f}·ln(C)"
        else:
            eq = f"{a:.3f} + {b:.3f}·(C^{p_opt:.3f}-1)/{p_opt:.3f}"
        params = (a, b, p_opt)

    return _make_fit(
        kind=kind,
        name=name,
        equation=eq,
        k_reg=3,
        params=params,
        y=y,
        y_hat=predict(x),
        predict=predict,
    )


def fit_shifted_log(
    x: np.ndarray, y: np.ndarray, s_median_cap: float = SHIFTED_LOG_S_MEDIAN_CAP
) -> FrontierFit:
    # Cap shift s to keep it interpretable as a fixed baseline overhead floor
    # rather than degenerating into a linear model when extrapolating right-tail costs.
    s_lo = float(np.min(x)) * 1e-4
    s_hi = max(float(np.median(x)) * s_median_cap, float(np.min(x)) * 10.0)
    log_lo, log_hi = np.log(s_lo), np.log(s_hi)

    grid = np.linspace(log_lo, log_hi, 151)
    Z = np.log(x[None, :] + np.exp(grid)[:, None])
    rss_grid = _ols_rss_batch(Z, y)
    ls0 = float(grid[int(np.argmin(rss_grid))])
    step = (log_hi - log_lo) / 75.0

    def obj(log_s: float) -> float:
        return _ols_from_feature(np.log(x + np.exp(log_s)), y)[2]

    res = minimize_scalar(
        obj,
        bounds=(max(log_lo, ls0 - step), min(log_hi, ls0 + step)),
        method="bounded",
    )
    s_opt = float(np.exp(res.x))
    a, b, _ = _ols_from_feature(np.log(x + s_opt), y)
    predict = lambda c, a_=a, b_=b, s_=s_opt: a_ + b_ * np.log(np.asarray(c, dtype=float) + s_)
    s_fmt = f"{s_opt:.4f}" if s_opt < 0.01 else f"{s_opt:.3f}"
    return _make_fit(
        kind="shifted_log",
        name="Shifted Log",
        equation=f"{a:.3f} + {b:.3f}·ln(C + {s_fmt})",
        k_reg=3,
        params=(a, b, s_opt),
        y=y,
        y_hat=predict(x),
        predict=predict,
    )


def fit_s_curve(x: np.ndarray, y: np.ndarray) -> FrontierFit:
    """Fit a + b / (1 + (half / C)^slope), a logistic curve in log cost."""
    lx = np.log(x)
    lo = (float(lx.min()) - HALFWAY_LOG_COST_MARGIN, S_CURVE_SLOPE_BOUNDS[0])
    hi = (float(lx.max()) + HALFWAY_LOG_COST_MARGIN, S_CURVE_SLOPE_BOUNDS[1])

    # Floor and height have a closed form, so scan the other two parameters and refine from the best.
    mids, slopes = (
        g.ravel() for g in np.meshgrid(np.linspace(lo[0], hi[0], 61), np.linspace(lo[1], hi[1], 61))
    )
    k = int(np.argmin(_ols_rss_batch(expit(slopes[:, None] * (lx - mids[:, None])), y)))
    a, b, _ = _ols_from_feature(expit(slopes[k] * (lx - mids[k])), y)
    res = least_squares(
        lambda q: q[0] + q[1] * expit(q[3] * (lx - q[2])) - y,
        (a, b, mids[k], slopes[k]),
        bounds=((-np.inf, 0.0, *lo), (np.inf, np.inf, *hi)),
        xtol=1e-12,
        ftol=1e-12,
        gtol=1e-12,
    )
    a, b, mid, slope = (float(v) for v in res.x)
    half = float(np.exp(mid))

    def predict(c: np.ndarray, a_=a, b_=b, mid_=mid, slope_=slope) -> np.ndarray:
        return a_ + b_ * expit(slope_ * (np.log(np.asarray(c, dtype=float)) - mid_))

    return _make_fit(
        kind="s_curve",
        name="S-Curve",
        equation=f"{a:.3f} + {b:.3f} / (1 + ({half:.4g}/C)^{slope:.3f})",
        k_reg=4,
        params=(a, b, half, slope),
        y=y,
        y_hat=predict(x),
        predict=predict,
    )


def fit_akaike_frontier(x: np.ndarray, y: np.ndarray) -> AkaikeFrontier:
    """
    Fit all four increasing families and combine them via AICc Akaike weights.

    Falls back to Semi-Log alone when n <= 5 (where k=4 AICc is undefined).
    """
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    c_semi = fit_semilog(x_arr, y_arr)
    if len(y_arr) <= 5:
        cands = [c_semi]
        weights = np.array([1.0], dtype=float)
    else:
        cands = [
            c_semi,
            fit_boxcox(x_arr, y_arr),
            fit_shifted_log(x_arr, y_arr),
            fit_s_curve(x_arr, y_arr),
        ]
        weights = compute_akaike_weights([c.aicc for c in cands])

    best = min(cands, key=lambda c: c.aicc)

    def predict(c: np.ndarray, cands_=cands, weights_=weights) -> np.ndarray:
        arr = np.asarray(c, dtype=float)
        out = np.zeros_like(arr, dtype=float)
        for wt, cand in zip(weights_, cands_):
            if wt > 0.0:
                out = out + wt * cand.predict(arr)
        return out

    y_hat = predict(x_arr)
    resid = y_arr - y_hat
    tss = float(np.sum((y_arr - np.mean(y_arr)) ** 2))
    rss = float(np.dot(resid, resid))
    r2 = 1.0 - rss / tss if tss > 0 else 1.0
    rmse = float(np.sqrt(rss / len(y_arr)))
    mae = float(np.mean(np.abs(resid)))

    return AkaikeFrontier(
        candidates=cands,
        weights=weights,
        best=best,
        r2=r2,
        rmse=rmse,
        mae=mae,
        predict=predict,
    )


def select_best_frontier(x: np.ndarray, y: np.ndarray) -> tuple[FrontierFit, list[FrontierFit]]:
    """Return (min-AICc FrontierFit, all candidates) for backward compatibility."""
    avg = fit_akaike_frontier(x, y)
    return avg.best, avg.candidates
