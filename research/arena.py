"""Map changes in effort to Agent Arena points and median dollars per task."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ARENA_PATH = Path(__file__).resolve().parents[1] / "data" / "historical" / "agent_arena.csv"
KEYS = ["Model", "Effort"]
HLE_WEIGHT = 0.25
TOKEN_WEIGHT = 1 - HLE_WEIGHT


@dataclass(frozen=True)
class Calibration:
    hle_scale: float
    token_scale: float
    score: float
    log_cost: float

    def index(self, data: pd.DataFrame) -> pd.Series:
        """Only index differences within a model are meaningful."""
        hle, tokens = _inputs(data)
        return HLE_WEIGHT * hle / self.hle_scale + TOKEN_WEIGHT * tokens / self.token_scale


def _inputs(data: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    hle, tokens = data["HLE-Diamond"], data["Output Tokens"]
    if not hle.between(0, 100).all():
        raise ValueError("Each setting needs HLE-Diamond in percentage points")
    if not (np.isfinite(tokens) & tokens.gt(0) & tokens.mod(1).eq(0)).all():
        raise ValueError("Each setting needs a positive integer AA output token count")
    return hle, np.log(tokens)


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


def calibration_pairs(measured: pd.DataFrame, extra: pd.DataFrame) -> pd.DataFrame:
    """Pool exact matches for calibration. Only models with paired scores contribute."""
    fields = [*KEYS, "Score", "Cost", "HLE-Diamond", "Output Tokens"]
    rows = pd.concat([measured[fields], extra[fields]], ignore_index=True)
    if rows.duplicated(KEYS).any():
        raise ValueError("Duplicate Arena setting in calibration")
    return rows[rows.Model.duplicated(keep=False)].copy()


def calibrate(measured: pd.DataFrame, extra: pd.DataFrame) -> Calibration:
    """Fit one index and two conversions using only within-model differences."""
    pairs = calibration_pairs(measured, extra)
    hle, tokens = _inputs(pairs)
    data = pd.DataFrame({"hle": hle, "tokens": tokens, "score": pairs.Score, "log_cost": np.log(pairs.Cost)})
    centered = data - data.groupby(pairs.Model).transform("mean")
    scales = centered[["hle", "tokens"]].std(ddof=0)
    if not (scales > 0).all():
        raise ValueError("Need within-model variation in HLE and log tokens")
    x = HLE_WEIGHT * centered.hle / scales.hle + TOKEN_WEIGHT * centered.tokens / scales.tokens
    slopes = x @ centered[["score", "log_cost"]] / (x @ x)
    if not (np.isfinite(slopes) & slopes.gt(0)).all():
        raise ValueError("Need positive within-model score and cost slopes")
    return Calibration(float(scales.hle), float(scales.tokens), float(slopes.score), float(slopes.log_cost))


def check_extrapolation(measured: pd.DataFrame, extra: pd.DataFrame) -> pd.DataFrame:
    """Hide each endpoint, excluding its entire model from calibration."""
    rows = []
    for model, group in pd.concat([measured, extra], ignore_index=True).groupby("Model"):
        if len(group) < 2:
            continue
        slopes = calibrate(measured[measured.Model != model], extra[extra.Model != model])
        ordered = group.assign(**{"Effort Index": slopes.index(group)}).sort_values("Effort Index")
        for idx in (ordered.index[0], ordered.index[-1]):
            target, anchors = ordered.loc[idx], ordered.drop(idx)
            score, cost, _ = _estimate(target["Effort Index"], anchors, slopes)
            rows.append(
                {
                    "Model": model,
                    "Effort": target.Effort,
                    "Measured Score": target.Score,
                    "Predicted Score": score,
                    "Score Error": score - target.Score,
                    "Measured Cost": target.Cost,
                    "Predicted Cost": cost,
                    "Cost Error Factor": max(cost / target.Cost, target.Cost / cost),
                }
            )
    return pd.DataFrame(rows)


def _estimate(index: float, anchors: pd.DataFrame, slopes: Calibration) -> tuple[float, float, str]:
    """Share anchors and index distance for Arena points and log dollars per task."""
    ordered = anchors.sort_values("Effort Index")
    xs = ordered["Effort Index"].to_numpy()
    scores = ordered.Score.to_numpy()
    logs = np.log(ordered.Cost.to_numpy())
    if (np.diff(xs) == 0).any():
        raise ValueError("Ambiguous same-model anchors with identical effort indices")
    if xs[0] <= index <= xs[-1]:
        return float(np.interp(index, xs, scores)), float(np.exp(np.interp(index, xs, logs))), "Interpolated"
    k = 0 if index < xs[0] else -1
    gap = index - xs[k]
    return (
        float(scores[k] + slopes.score * gap),
        float(np.exp(logs[k] + slopes.log_cost * gap)),
        "Extrapolated",
    )


def scale_efforts(features: pd.DataFrame, measurements: pd.DataFrame, slopes: Calibration) -> pd.DataFrame:
    """Keep exact Arena results. Missing efforts must have a measured sibling."""
    df = features.merge(measurements, on=KEYS, how="left", validate="1:1")
    observed = df.Score.notna()
    if not observed.equals(df.Cost.notna()):
        raise ValueError("Arena scores and prices must come in pairs")
    df["Effort Index"] = slopes.index(df)
    anchors = df[observed]
    missing = sorted(set(df.Model) - set(anchors.Model))
    if missing:
        raise ValueError(f"Missing same-model Arena measurement for {', '.join(missing)}")
    df["Source"] = "Measured"
    df["Preliminary"] = df.Preliminary.eq(True)
    for model, group in anchors.groupby("Model"):
        for i in df.index[~observed & df.Model.eq(model)]:
            df.at[i, "Score"], df.at[i, "Cost"], df.at[i, "Source"] = _estimate(
                df.at[i, "Effort Index"], group, slopes
            )
            df.at[i, "Preliminary"] = group.Preliminary.any()
    df["Cost Source"] = df.Source
    return df
