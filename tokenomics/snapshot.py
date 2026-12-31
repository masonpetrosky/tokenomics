"""Import a dated Artificial Analysis profile export and score its rolling cohort."""

import argparse
import gzip
import hashlib
import json
import math
from collections import Counter
from collections.abc import Iterable
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from .config import DATA_DIR

SNAPSHOT = DATA_DIR / "aa_tasks.csv"
AGE_LIMIT_MONTHS = 3
ELO = "AA-Briefcase"
ELO_SCALE = 1500.0
INDEX_VERSION = "5.1.1"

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


def import_profiles(
    profiles: Iterable[dict],
    as_of: pd.Timestamp,
    *,
    assume_version: str | None = None,
    counts: Counter | None = None,
) -> pd.DataFrame:
    """Select complete, active settings from the raw profile feed, one per AA ID."""
    counts = Counter() if counts is None else counts
    seen, rows = set(), []
    for profile in profiles:
        key = profile["id"]
        if key in seen:
            raise ValueError(f"Duplicate AA setting {key}")
        seen.add(key)
        if not isinstance(profile.get("deprecated"), bool):
            raise ValueError(f"Expected a boolean deprecated flag for AA setting {key}")
        if profile["deprecated"]:
            counts["deprecated"] += 1
            continue
        if not in_window(iso_date(profile["releaseDate"]), as_of):
            counts["outside window"] += 1
            continue
        scores = [profile.get(field) for _, _, field, _, _ in BENCHMARKS]
        briefcase = profile.get("briefcaseBreakdown") or {}
        scores[TESTS.index("AA-Briefcase")] = (briefcase.get("overall") or {}).get("elo")

        costs = profile.get("intelligenceIndexCostPerTask") or {}
        version = costs.get("version")
        if version is not None and str(version).removeprefix("v") != INDEX_VERSION:
            raise ValueError(f"Unexpected AA index version for {key}")
        parts = costs.get("evaluations") or []
        if parts:
            slugs = {p.get("slug") for p in parts}
            if len(slugs) != len(parts) or not slugs.issubset({test[1] for test in BENCHMARKS}):
                raise ValueError(f"Unexpected AA evaluation slugs for {key}")
            weights = {test[1]: test[3] for test in BENCHMARKS}
            if any("weight" in part for part in parts):
                for part in parts:
                    w = part.get("weight")
                    if not numeric(w) or not math.isclose(w, weights[part["slug"]], rel_tol=1e-10):
                        raise ValueError(f"Unexpected AA weight for {key} on {part['slug']}")
            elif len(parts) == len(TESTS) and version is None and assume_version != INDEX_VERSION:
                raise ValueError(
                    f"Missing AA index metadata for {key}. Verify weights before using --assume-aa-version {INDEX_VERSION}"
                )
        if not all(map(numeric, scores)):
            counts["incomplete scores"] += 1
            continue
        weighted = {item["slug"]: item.get("weightedCostPerTask") for item in parts}
        values = [weighted.get(slug) for _, slug, *_ in BENCHMARKS]
        if not all(numeric(v) and v > 0 for v in values):
            counts["incomplete prices"] += 1
            continue
        if not math.isclose(sum(values), costs["cost"]["total"], rel_tol=1e-10):
            raise ValueError(f"Unexpected AA cost breakdown for {key}. Check the index version.")
        metadata = (
            "weights"
            if any("weight" in p for p in parts)
            else ("version" if version is not None else "assumed")
        )
        counts["verified via " + metadata if metadata != "assumed" else "assumed"] += 1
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
    counts["included"] = len(rows)
    frame = pd.DataFrame(rows)
    validate(frame)
    return frame.sort_values(["Model", "Effort"])


def validate_labels(frame, fields):
    for field in fields:
        if not frame[field].map(lambda v: isinstance(v, str) and bool(v.strip()) and v == v.strip()).all():
            raise ValueError(f"Expected nonempty, trimmed text in {field}")


def validate(frame: pd.DataFrame) -> None:
    required = {"AA ID", "Model", "Effort", "Released", "Snapshot", "Provider", "Profile", *TESTS, *COSTS}
    if missing := required - set(frame):
        raise ValueError(f"Missing snapshot fields: {sorted(missing)}")
    if frame.empty or frame["Snapshot"].nunique() != 1 or frame.isna().any().any():
        raise ValueError("Supply one nonempty, complete AA snapshot")
    validate_labels(frame, ["AA ID", "Model", "Effort", "Provider", "Profile"])
    if (frame.groupby("Model")[["Provider", "Profile"]].nunique() > 1).any(axis=None):
        raise ValueError("Conflicting provider or profile for a release")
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
    if (frame[TESTS].drop(columns=ELO).mean() <= 0).any():
        raise ValueError("Each benchmark must have a positive reference mean")


def load_snapshot(path: Path = SNAPSHOT) -> pd.DataFrame:
    frame = pd.read_csv(path, converters={name: float for name in TESTS + COSTS})
    validate(frame)
    return frame


def relative_scores(frame: pd.DataFrame, elo_scale: float = ELO_SCALE) -> pd.DataFrame:
    """Preserve Elo differences under any translation of the rating origin."""
    values = frame[TESTS]
    means = values.mean()
    result = values.div(means.mask(means.index == ELO, 1.0))
    result[ELO] = 1 + (values[ELO] - means[ELO]) / elo_scale
    return result


def score_snapshot(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute all references before any frontier, provider or plan selection."""
    validate(frame)
    means = frame[TESTS].mean()
    prices = frame[COSTS].mean().set_axis(TESTS)
    weights = prices / prices.sum()
    result = frame.drop(columns=TESTS + COSTS).copy()
    result["Score"] = 100 * (relative_scores(frame) @ weights)
    result["Cost"] = frame[COSTS].mean(axis=1)
    refs = pd.DataFrame({"Average Score": means, "Average Cost": prices, "Weight": weights})
    return result, refs.rename_axis("Benchmark").reset_index()


def snapshot_digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def save_snapshot(frame: pd.DataFrame, path: Path = SNAPSHOT, *, manifest: dict | None = None) -> None:
    """Check the CSV round trip before replacing the last good input."""
    validate(frame)
    with TemporaryDirectory(dir=path.parent, prefix=".build-") as tmp:
        candidate = Path(tmp) / path.name
        frame.to_csv(candidate, index=False, lineterminator="\n")
        reloaded = load_snapshot(candidate)
        if not frame.reset_index(drop=True).astype({c: float for c in TESTS + COSTS}).equals(reloaded):
            raise ValueError("Snapshot values or column types changed during CSV export")
        created = None
        if manifest is not None:
            snapshot_hash = snapshot_digest(candidate)
            metadata = path.parent / "imports" / snapshot_hash
            metadata.mkdir(parents=True, exist_ok=True)
            record = Path(tmp) / "event.json"
            record.write_text(
                json.dumps(dict(manifest, snapshot_sha256=snapshot_hash), indent=2, sort_keys=True) + "\n",
                encoding="utf8",
                newline="\n",
            )
            event = hashlib.sha256(record.read_bytes()).hexdigest()
            target = metadata / f"{event}.json"
            if target.exists():
                if target.read_bytes() != record.read_bytes():
                    raise ValueError("Corrupt import record")
            else:
                record.replace(target)
                created = target
        try:
            candidate.replace(path)
        except OSError:
            if created:
                created.unlink(missing_ok=True)
            raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profiles", type=Path, help="AA profiles in JSON Lines format, optionally gzipped")
    parser.add_argument("--as-of", type=iso_date, required=True, help="Snapshot date YYYY-MM-DD")
    parser.add_argument(
        "--assume-aa-version",
        choices=[INDEX_VERSION],
        help="Confirm independently reviewed weights for a metadata-free export",
    )
    args = parser.parse_args()
    counts = Counter()
    opener = gzip.open if args.profiles.suffix == ".gz" else open
    with opener(args.profiles, "rt", encoding="utf-8") as stream:
        result = import_profiles(
            map(json.loads, stream), args.as_of, assume_version=args.assume_aa_version, counts=counts
        )
    print(dict(counts))
    with args.profiles.open("rb") as raw:
        digest = hashlib.file_digest(raw, "sha256").hexdigest()
    manifest = {
        "as_of": args.as_of.date().isoformat(),
        "index_version": INDEX_VERSION,
        "assume_version": args.assume_aa_version,
        "input_sha256": digest,
        "counts": dict(counts),
    }
    save_snapshot(result, manifest=manifest)
    print(f"Imported {len(result)} settings across {result.Model.nunique()} model releases.")
