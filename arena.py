"""Map changes in effort to Agent Arena points and median dollars per task."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ARENA_PATH = Path(__file__).resolve().parent / "data" / "agent_arena.csv"
KEYS = ["Model", "Effort"]


@dataclass(frozen=True)
class Slopes:
    score: float  # Arena points per AA composite unit
    cost: float  # elasticity of Arena task cost with respect to AA run cost


def read_measurements(as_of: pd.Timestamp, path: Path = ARENA_PATH) -> pd.DataFrame:
    """Require a single dated snapshot of exact model/effort matches with P50 costs."""
    rows = pd.read_csv(path, parse_dates=["Snapshot"])
    if rows.empty or not rows.Snapshot.eq(as_of).all():
        raise ValueError("Arena snapshot must match the results date")
    if rows.duplicated(KEYS).any() or rows[KEYS].isna().any(axis=None):
        raise ValueError("Each Arena observation needs a unique model and effort")
    if not (
        np.isfinite(rows[["Score", "Cost", "CI Low", "CI High"]].to_numpy()).all()
        and (rows.Cost > 0).all()
        and rows.Score.between(rows["CI Low"], rows["CI High"]).all()
        and rows.Preliminary.isin([True, False]).all()
    ):
        raise ValueError("Invalid Arena observation, cost, preliminary flag or interval")
    return rows


def _within_slope(data: pd.DataFrame, x: str, y: str, *, log: bool = False) -> float:
    """Fit a shared slope with a separate intercept per model. Singletons contribute zero."""
    values = data[[x, y]]
    if log:
        values = np.log(values)
    centered = values - values.groupby(data.Model).transform("mean")
    dx, dy = centered[x].to_numpy(), centered[y].to_numpy()
    if dx @ dx <= 0 or dx @ dy <= 0:
        raise ValueError(f"Cannot calibrate {y} without positive within-model variation")
    return float((dx @ dy) / (dx @ dx))


def calibrate(measured: pd.DataFrame) -> Slopes:
    """Only directly observed settings determine the two conversions."""
    return Slopes(
        _within_slope(measured, "AA Composite", "Score"),
        _within_slope(measured, "AA Cost", "Cost", log=True),
    )


def check_extrapolation(measured: pd.DataFrame) -> pd.DataFrame:
    """Predict each paired model's Max from Medium using only other models' slopes."""
    rows = []
    for model, group in measured.groupby("Model"):
        efforts = group.set_index("Effort")
        if not {"medium", "max"}.issubset(efforts.index):
            continue
        others = measured[measured.Model != model]
        if not others.Model.duplicated().any():
            continue
        slopes = calibrate(others)
        lo, hi = efforts.loc["medium"], efforts.loc["max"]
        score = lo.Score + slopes.score * (hi["AA Composite"] - lo["AA Composite"])
        cost = lo.Cost * (hi["AA Cost"] / lo["AA Cost"]) ** slopes.cost
        rows.append(
            {
                "Model": model,
                "Effort": "max",
                "Measured Score": hi.Score,
                "Predicted Score": score,
                "Score Error": score - hi.Score,
                "Measured Cost": hi.Cost,
                "Predicted Cost": cost,
            }
        )
    return pd.DataFrame(rows)


def _estimate(x: float, xs: np.ndarray, ys: np.ndarray, slope: float) -> tuple[float, str]:
    """Interpolate between adjacent measurements or extend from the nearest endpoint."""
    order = xs.argsort()
    xs, ys = xs[order], ys[order]
    if (np.diff(xs) == 0).any():
        raise ValueError("Ambiguous same-model anchors with identical AA values")
    if xs[0] <= x <= xs[-1]:
        return float(np.interp(x, xs, ys)), "Interpolated"
    k = 0 if x < xs[0] else -1
    return float(ys[k] + slope * (x - xs[k])), "Extrapolated"


def scale_efforts(
    features: pd.DataFrame, measurements: pd.DataFrame, slopes: Slopes | None = None
) -> tuple[pd.DataFrame, Slopes]:
    """Keep exact Arena results. Missing efforts must have a measured sibling.

    Score and price use separate predictors. In particular, an expensive effort can
    lie inside the measured quality range while costing more than either anchor.
    """
    df = features.merge(measurements, on=KEYS, how="left", validate="1:1")
    observed = df.Score.notna()
    if not observed.equals(df.Cost.notna()):
        raise ValueError("Arena scores and prices must come in pairs")
    if not np.isfinite(df[["AA Composite", "AA Cost"]]).all(axis=None) or (df["AA Cost"] <= 0).any():
        raise ValueError("Each setting needs a finite AA composite and positive run cost")
    anchors = df[observed]
    missing = sorted(set(df.Model) - set(anchors.Model))
    if missing:
        raise ValueError(f"Missing same-model Arena measurement for {', '.join(missing)}")
    slopes = slopes or calibrate(anchors)
    df["Source"] = df["Cost Source"] = "Measured"
    df["Preliminary"] = df.Preliminary.eq(True)
    for model, group in anchors.groupby("Model"):
        targets = df.index[~observed & df.Model.eq(model)]
        scores = group["AA Composite"].to_numpy()
        costs = np.log(group["AA Cost"].to_numpy())
        for i in targets:
            df.at[i, "Score"], df.at[i, "Source"] = _estimate(
                df.at[i, "AA Composite"], scores, group.Score.to_numpy(), slopes.score
            )
            log_cost, df.at[i, "Cost Source"] = _estimate(
                np.log(df.at[i, "AA Cost"]), costs, np.log(group.Cost.to_numpy()), slopes.cost
            )
            df.at[i, "Cost"] = np.exp(log_cost)
            df.at[i, "Preliminary"] = group.Preliminary.any()
    return df, slopes
