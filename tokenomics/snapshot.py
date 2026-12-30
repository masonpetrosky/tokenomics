"""Import a dated Artificial Analysis profile export and score its rolling cohort."""

import argparse
import gzip
import json
import math
from collections.abc import Iterable
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from .config import DATA_DIR

SNAPSHOT = DATA_DIR / "aa_tasks.csv"
AGE_LIMIT_MONTHS = 3

# AA v5.1.1. Profile costs include AA's index weights. Undo these once to
# recover the cost of one task on each test. Two scores use native points.
# label, profile cost key, score key, AA index weight, unit conversion
BENCHMARKS = (
    ("FrontierPhysics", "frontierphysics", "frontierphysics", 0.10, 100),
    ("Terminal-Bench-Science", "terminal-bench-science", "terminalBenchScience", 0.15, 100),
    ("AA-Briefcase", "aa-briefcase", "briefcase", 0.15, 1),
    ("FrontierCode-AA", "frontiercode-2-0", "frontiercode20", 0.15, 100),
    ("Terminal-Bench 4.1", "terminalbench-4-1", "terminalBench41", 0.10, 100),
    ("AutomationBench-AA", "automationbench-aa", "automationbenchPartialScore", 0.05, 100),
    ("GDP.pdf", "gdp-pdf", "gdpPdfAllPass", 0.05, 100),
    ("HLE-Diamond", "hle-diamond", "hleDiamond", 0.10, 100),
    ("AA-Omniscience", "omniscience", "omniscience", 0.15, 1),
)
TESTS = [row[0] for row in BENCHMARKS]
COSTS = [name + " USD/task" for name in TESTS]


PERCENTAGES = [name for name, *_, scale in BENCHMARKS if scale == 100]


def iso_date(value: str) -> pd.Timestamp:
    if not isinstance(value, str) or len(value) != 10 or date.fromisoformat(value).isoformat() != value:
        raise ValueError(f"Expected YYYY-MM-DD, got {value!r}")
    return pd.Timestamp(value)


def in_window(released, as_of):
    return (released > as_of - pd.DateOffset(months=AGE_LIMIT_MONTHS)) & (released <= as_of)


def numeric(value):
    return type(value) in (int, float) and math.isfinite(value)


def import_profiles(profiles: Iterable[dict], as_of: pd.Timestamp) -> pd.DataFrame:
    """Select complete, active settings from the raw profile feed, one per AA ID."""
    seen, rows = set(), []
    for profile in profiles:
        key = profile["id"]
        if key in seen:
            raise ValueError(f"Duplicate AA setting {key}")
        seen.add(key)
        if not isinstance(profile.get("deprecated"), bool):
            raise ValueError(f"Expected a boolean deprecated flag for AA setting {key}")
        if profile["deprecated"] or not in_window(iso_date(profile["releaseDate"]), as_of):
            continue
        scores = [profile.get(field) for _, _, field, _, _ in BENCHMARKS]
        briefcase = profile.get("briefcaseBreakdown") or {}
        scores[TESTS.index("AA-Briefcase")] = (briefcase.get("overall") or {}).get("elo")
        if not all(map(numeric, scores)):
            continue
        costs = profile.get("intelligenceIndexCostPerTask") or {}
        parts = costs.get("evaluations") or []
        weighted = {item["slug"]: item.get("weightedCostPerTask") for item in parts}
        values = [weighted.get(slug) for _, slug, *_ in BENCHMARKS]
        if not all(numeric(v) and v > 0 for v in values):
            continue
        if len(parts) != len(TESTS) or not math.isclose(sum(values), costs["cost"]["total"], rel_tol=1e-10):
            raise ValueError(f"Unexpected AA cost breakdown for {key}. Check the index version.")
        model = profile["release"]["name"]
        effort = (profile.get("effort") or {}).get("slug")
        if not effort:
            effort = "non-reasoning" if profile["name"].endswith("(Non-reasoning)") else "unspecified"
        rows.append(
            {
                "Snapshot": as_of.date().isoformat(),
                "AA ID": key,
                "Model": model,
                "Effort": effort.lower(),
                "Provider": "Muse" if model.startswith("Muse ") else profile["creator"]["name"],
                "Released": profile["releaseDate"],
                "Profile": "https://artificialanalysis.ai/models/" + profile["release"]["slug"],
                **{name: score * scale for (name, _, _, _, scale), score in zip(BENCHMARKS, scores)},
                **{name: cost / test[3] for name, cost, test in zip(COSTS, values, BENCHMARKS)},
            }
        )
    frame = pd.DataFrame(rows)
    validate(frame)
    return frame.sort_values(["Model", "Effort"])


def validate(frame: pd.DataFrame) -> None:
    required = {"AA ID", "Model", "Effort", "Released", "Snapshot", "Provider", "Profile", *TESTS, *COSTS}
    if missing := required - set(frame):
        raise ValueError(f"Missing snapshot fields: {sorted(missing)}")
    if frame.empty or frame["Snapshot"].nunique() != 1 or frame.isna().any().any():
        raise ValueError("Supply one nonempty, complete AA snapshot")
    for column in ("AA ID", "Model", "Effort", "Provider", "Profile"):
        if not frame[column].map(lambda v: isinstance(v, str) and bool(v.strip()) and v == v.strip()).all():
            raise ValueError(f"Expected nonempty, trimmed text in {column}")
    if not frame.Profile.str.startswith("https://artificialanalysis.ai/models/").all():
        raise ValueError("Expected an AA model URL in Profile")
    if frame["AA ID"].duplicated().any() or frame.duplicated(["Model", "Effort"]).any():
        raise ValueError("Each AA ID and each model/effort pair must be unique")
    as_of = iso_date(frame["Snapshot"].iloc[0])
    if not in_window(frame["Released"].map(iso_date), as_of).all():
        raise ValueError("Release outside the three-month snapshot window")
    if not np.isfinite(frame[TESTS + COSTS].to_numpy(float)).all() or (frame[COSTS] <= 0).any().any():
        raise ValueError("Each setting requires all nine scores and positive task costs")
    for column in PERCENTAGES:
        if not frame[column].between(0, 100).all():
            raise ValueError(f"{column} must be between 0 and 100 percentage points")
    if (frame[TESTS].mean() <= 0).any():
        raise ValueError("Each benchmark must have a positive reference mean")


def load_snapshot(path: Path = SNAPSHOT) -> pd.DataFrame:
    frame = pd.read_csv(path, converters={name: float for name in TESTS + COSTS})
    validate(frame)
    return frame


def score_snapshot(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute all references before any frontier, provider or plan selection."""
    validate(frame)
    means = frame[TESTS].mean()
    prices = frame[COSTS].mean().set_axis(TESTS)
    weights = prices / prices.sum()
    result = frame.drop(columns=TESTS + COSTS).copy()
    result["Score"] = 100 * (frame[TESTS].div(means) @ weights)
    result["Cost"] = frame[COSTS].mean(axis=1)
    refs = pd.DataFrame({"Average Score": means, "Average Cost": prices, "Weight": weights})
    return result, refs.rename_axis("Benchmark").reset_index()


def save_snapshot(frame: pd.DataFrame, path: Path = SNAPSHOT) -> None:
    """Check the CSV round trip before replacing the last good input."""
    validate(frame)
    with TemporaryDirectory(dir=path.parent, prefix=".build-") as tmp:
        candidate = Path(tmp) / path.name
        frame.to_csv(candidate, index=False)
        reloaded = load_snapshot(candidate)
        if not frame.reset_index(drop=True).astype({c: float for c in TESTS + COSTS}).equals(reloaded):
            raise ValueError("Snapshot values or column types changed during CSV export")
        candidate.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profiles", type=Path, help="AA profiles in JSON Lines format, optionally gzipped")
    parser.add_argument("--as-of", type=iso_date, required=True, help="Snapshot date YYYY-MM-DD")
    args = parser.parse_args()
    opener = gzip.open if args.profiles.suffix == ".gz" else open
    with opener(args.profiles, "rt", encoding="utf-8") as stream:
        result = import_profiles(map(json.loads, stream), args.as_of)
    save_snapshot(result)
    print(f"Imported {len(result)} settings across {result.Model.nunique()} model releases.")
