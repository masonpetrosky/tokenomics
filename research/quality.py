"""Optional research on Arena measurement error. No ranking or dashboard imports this module."""

import itertools
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.stats import truncnorm

STANDARD_EFFORT = ("low", "medium", "high", "xhigh", "max")


def attach_intervals(raw: pd.DataFrame, intervals: pd.DataFrame) -> pd.DataFrame:
    """Never silently apply a CI from a different effort or score snapshot."""
    keys = ["Model", "Effort"]
    df = raw.merge(intervals, how="left", on=keys, validate="1:1")
    measured = df["Arena Score"].notna()
    cols = ["Reported", "Arena_CI_Low", "Arena_CI_High"]
    values = df.loc[measured, cols].to_numpy(float)
    if (
        len(intervals) != measured.sum()
        or not np.isfinite(values).all()
        or intervals["Snapshot"].isna().any()
        or intervals["Snapshot"].nunique() != 1
        or not np.array_equal(values[:, 0], df.loc[measured, "Arena Score"])
        or not ((values[:, 1] < values[:, 0]) & (values[:, 0] < values[:, 2])).all()
    ):
        raise ValueError("Supply matching 95% Arena intervals for all and only measured settings")
    df["Arena_SE"] = (df["Arena_CI_High"] - df["Arena_CI_Low"]) / (2 * 1.96)
    return df.drop(columns="Reported")


@dataclass
class QualityModel:
    beta: float
    beta_se: float
    residual_sd: float
    groups: list[np.ndarray]
    ordered: list[np.ndarray]
    features: np.ndarray
    reports: np.ndarray
    sampling_se: np.ndarray


def fit_quality(df: pd.DataFrame, minimum: float) -> QualityModel:
    """Separate between-effort mismatch from known sampling variance by REML.

    Within each model, difference from one reference to remove its intercept.
    Contrasts against a common reference share that reference's variance.
    This works with any number of measured settings, including triples.
    """
    z = df["Pairwise_Elo_Avg"].to_numpy(float)
    y = df["Arena Score"].to_numpy(float)
    se = df["Arena_SE"].to_numpy(float)
    groups = list(df.groupby("Model", sort=False).indices.values())
    order = df["Effort"].map({name: i for i, name in enumerate(STANDARD_EFFORT)}).to_numpy()
    ordered = []
    contrasts = []
    for group in groups:
        eligible = group[np.isfinite(order[group])]
        if len(eligible) > 1:
            ordered.append(eligible[np.argsort(order[eligible])])
        ids = group[(y[group] >= minimum) & np.isfinite(z[group])]
        if len(ids) > 1:
            contrasts.append((z[ids[1:]] - z[ids[0]], y[ids[1:]] - y[ids[0]], se[ids] ** 2))
    if sum(len(x) for x, _, _ in contrasts) < 2:
        raise ValueError("Need at least two measured within-model contrasts to fit effort uncertainty")

    def profile(sd):
        info = xy = yy = logdet = 0.0
        for x, target, var in contrasts:
            v = var + sd**2
            cov = np.diag(v[1:]) + v[0]
            wx, wy = np.linalg.solve(cov, np.column_stack((x, target))).T
            info += x @ wx
            xy += x @ wy
            yy += target @ wy
            logdet += np.linalg.slogdet(cov)[1]
        if info <= 0:
            raise ValueError("Measured efforts provide no Briefcase variation")
        return logdet + np.log(info) + yy - xy**2 / info, xy / info, info**-0.5

    upper = max(1.0, np.ptp(y[np.isfinite(y)]))
    fit = minimize_scalar(lambda sd: profile(sd)[0], bounds=(0, upper), method="bounded")
    if not fit.success:
        raise RuntimeError("Arena variance fit failed")
    sd = fit.x if fit.fun < profile(0)[0] else 0.0
    _, beta, beta_se = profile(sd)
    return QualityModel(beta, beta_se, sd, groups, ordered, z, y, se)


def sample_quality(model: QualityModel, n: int, rng: np.random.Generator) -> np.ndarray:
    """Draw underlying scores given the data. No second layer of measurement noise.

    With a flat model intercept, independent effort residuals of variance q and
    known observation variance v, each anchor informs the intercept with precision
    1/(q+v). At a measured level condition the residual on that same report.
    """
    beta = truncnorm.rvs(
        -model.beta / model.beta_se,
        np.inf,
        loc=model.beta,
        scale=model.beta_se,
        size=(n, 1),
        random_state=rng,
    )
    q = model.residual_sd**2
    result = np.empty((n, len(model.reports)))
    for ids in model.groups:
        seen = np.isfinite(model.reports[ids])
        y = model.reports[ids[seen]]
        v = model.sampling_se[ids[seen]] ** 2
        if not len(y):
            raise ValueError("No Arena anchor for model")
        if len(ids) == 1:
            # A lone measurement needs no Briefcase row or effort model.
            result[:, ids[0]] = rng.normal(y[0], np.sqrt(v[0]), n)
            continue
        z = model.features[ids]
        if not np.isfinite(z).all():
            raise ValueError("Missing Analytical Quality or Presentation Elo for a multi-effort model")
        weights = 1 / (q + v)
        intercept = (y - beta * z[seen]) @ (weights / weights.sum())
        intercept += rng.normal(0, 1 / np.sqrt(weights.sum()), n)
        trend = intercept[:, None] + beta * z
        eps = rng.standard_normal(trend.shape)
        scores = trend + model.residual_sd * eps
        scores[:, seen] = (v * trend[:, seen] + q * y) / (q + v) + np.sqrt(q * v / (q + v)) * eps[:, seen]
        result[:, ids] = scores
    return result


def _isotonic(block: np.ndarray) -> np.ndarray:
    """Equal-weight isotonic regression, vectorized over draws of short ladders.

    The fitted value at i is the maximum over starts <= i of the minimum
    interval mean over ends >= i. Reuse the exact same means for tied blocks.
    """
    width = block.shape[1]
    if width < 2:
        return block
    means = {(i, j): block[:, i : j + 1].mean(axis=1) for i in range(width) for j in range(i, width)}
    return np.column_stack(
        [
            np.maximum.reduce(
                [np.minimum.reduce([means[i, j] for j in range(k, width)]) for i in range(k + 1)]
            )
            for k in range(width)
        ]
    )


def order_quality(draws: np.ndarray, model: QualityModel) -> np.ndarray:
    """Project each standard ladder before filtering. Keep inferred settings
    from pulling measured anchors. Conflicts may tie. Costs are never sorted.
    """
    out = draws.copy()
    for ids in model.ordered:
        anchors = np.flatnonzero(np.isfinite(model.reports[ids]))
        if len(anchors) > 1:
            out[:, ids[anchors]] = _isotonic(draws[:, ids[anchors]])
        bounds = [-1, *anchors, len(ids)]
        for left, right in itertools.pairwise(bounds):
            missing = ids[left + 1 : right]
            if not len(missing):
                continue
            lower = out[:, ids[left], None] if left >= 0 else -np.inf
            upper = out[:, ids[right], None] if right < len(ids) else np.inf
            out[:, missing] = np.clip(_isotonic(draws[:, missing]), lower, upper)
    return out
