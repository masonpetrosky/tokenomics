"""
Principled Pareto-frontier curve fitting and selection.

Evaluates three strictly increasing, strictly concave (in cost C) diminishing-returns
families via exact 1D-profiled OLS and selects the best parsimonious model using
small-sample corrected Akaike Information Criterion (AICc, counting sigma^2 per
Burnham & Anderson 2002):

  1. Semi-Log (k_reg = 2):       a + b * ln(C),                 b > 0
  2. Box-Cox Power (k_reg = 3):  a + b * (C^p - 1) / p,         b > 0, p in [-0.5, 0.5]
     - p > 0: Power Law          a0 + b0 * C^p
     - p < 0: Saturating Power   S_max - b0 * C^(-|p|)
  3. Shifted Log (k_reg = 3):    a + b * ln(C + s),             b > 0, s > 0
"""

from dataclasses import dataclass
from typing import Callable

import numpy as np
from scipy.optimize import minimize_scalar


@dataclass
class FrontierFit:
    kind: str  # "semilog" | "power" | "saturating_power" | "shifted_log"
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


def compute_aicc(rss: float, n: int, k_reg: int) -> tuple[float, float]:
    """Return (AIC, AICc) for Gaussian OLS/NLS with k = k_reg + 1 (including sigma^2)."""
    k = k_reg + 1
    mse = max(rss / n, 1e-12)
    aic = n * np.log(mse) + 2.0 * k
    if n - k - 1 <= 0:
        return float(aic), float("inf")
    aicc = aic + (2.0 * k * (k + 1.0)) / (n - k - 1.0)
    return float(aic), float(aicc)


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
        equation=f"{a:.1f} + {b:.1f}·ln(C)",
        k_reg=2,
        params=(a, b),
        y=y,
        y_hat=predict(x),
        predict=predict,
    )


def fit_boxcox(x: np.ndarray, y: np.ndarray, p_bounds: tuple[float, float] = (-0.5, 0.5)) -> FrontierFit:
    lx = np.log(x)

    def feat(c: np.ndarray, p: float) -> np.ndarray:
        if abs(p) < 1e-5:
            return np.log(c)
        return (np.power(c, p) - 1.0) / p

    def obj(p: float) -> float:
        return _ols_from_feature(feat(x, p), y)[2]

    grid = np.linspace(p_bounds[0], p_bounds[1], 201)
    p0 = float(grid[int(np.argmin([obj(float(p)) for p in grid]))])
    step = (p_bounds[1] - p_bounds[0]) / 100.0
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
        eq = f"{a0:.1f} + {b0:.1f}·C^{p_opt:.3f}"
        params = (a0, b0, p_opt)
    elif p_opt < -0.005:
        s_max = a - b / p_opt
        b0 = -b / p_opt
        kind = "saturating_power"
        name = "Saturating Power"
        eq = f"{s_max:.1f} - {b0:.1f}·C^{p_opt:.3f}"
        params = (s_max, b0, p_opt)
    else:
        kind = "power"
        name = "Box-Cox Power"
        eq = f"{a:.1f} + {b:.1f}·(C^{p_opt:.3f}-1)/{p_opt:.3f}"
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


def fit_shifted_log(x: np.ndarray, y: np.ndarray) -> FrontierFit:
    s_lo = float(np.min(x)) * 1e-4
    s_hi = float(np.max(x)) * 2.0
    log_lo, log_hi = np.log(s_lo), np.log(s_hi)

    def obj(log_s: float) -> float:
        return _ols_from_feature(np.log(x + np.exp(log_s)), y)[2]

    grid = np.linspace(log_lo, log_hi, 201)
    ls0 = float(grid[int(np.argmin([obj(float(ls)) for ls in grid]))])
    step = (log_hi - log_lo) / 100.0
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
        equation=f"{a:.1f} + {b:.1f}·ln(C + {s_fmt})",
        k_reg=3,
        params=(a, b, s_opt),
        y=y,
        y_hat=predict(x),
        predict=predict,
    )


def select_best_frontier(x: np.ndarray, y: np.ndarray) -> tuple[FrontierFit, list[FrontierFit]]:
    """
    Fit all three monotone-concave candidate families and return (best_by_AICc, candidates).

    Falls back to Semi-Log automatically when n <= 5 (where k=4 AICc is undefined).
    """
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    c_semi = fit_semilog(x_arr, y_arr)
    if len(y_arr) <= 5:
        return c_semi, [c_semi]
    c_bc = fit_boxcox(x_arr, y_arr)
    c_sl = fit_shifted_log(x_arr, y_arr)
    cands = [c_semi, c_bc, c_sl]
    best = min(cands, key=lambda c: c.aicc)
    return best, cands
