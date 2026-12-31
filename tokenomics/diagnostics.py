"""Same-cohort stress tests and join diagnostics for the public reports."""

import numpy as np
import pandas as pd

from .arena import score_arena, within_slope
from .config import DATA_DIR
from .frontier import BUDGET_HIGH, BUDGET_LOW, HOURLY_RANGE, fit_budget_frontier


def comparison(rows, costs, low, high):
    """Rank the same settings at one cost basis, preserving ties."""
    if not costs or min(costs) >= high:
        return {}
    q = np.array([r["score"] for r in rows])
    fit, _ = fit_budget_frontier(costs, q, low, high)
    ranks = pd.Series(q - fit.slope * np.log2(costs)).rank(method="min", ascending=False)
    return {r["id"]: int(rank) for r, rank in zip(rows, ranks, strict=True)}


def slope_trials(arena):
    """Drop one release from calibration while retaining its measured anchors."""
    measured = arena[arena.Source == "Measured"]
    values = measured[["AAQuality", "Score"]]
    centered = values - values.groupby(measured.Model).transform("mean")
    errors = []
    trials = {
        "Published": arena.Score,
        "Nearest anchor": arena.Score.where(arena.Source != "Extrapolated", arena["Anchor score"]),
    }
    for name, group in measured.groupby("Model"):
        if group.AAQuality.nunique() < 2:
            continue
        other = centered.loc[measured.Model != name]
        rate = within_slope(other.rename(columns={"AAQuality": "Score", "Score": "Arena"}))
        if rate is None:
            continue
        tested = arena["Anchor score"] + arena["Signed gap"] * rate
        trials[f"Omit {name} from slope"] = arena.Score.where(arena.Source != "Extrapolated", tested)
        # One contrast per release, regardless of endpoint order.
        endpoints = group.sort_values("AAQuality")
        a, b = endpoints.iloc[0], endpoints.iloc[-1]
        errors.append(
            dict(model=name, error=round(abs(b.Score - a.Score - rate * (b.AAQuality - a.AAQuality)), 2))
        )
    return trials, errors


def arena_checks(arena, records):
    trials, errors = slope_trials(arena)
    summaries = []
    for label, series in trials.items():
        scores = dict(zip(arena["AA ID"], series, strict=True))
        for basis, low, high in [("task", BUDGET_LOW, BUDGET_HIGH), ("hour", *HOURLY_RANGE)]:
            selected = [r for r in records if basis == "task" or "hourCost" in r]
            costs = [r["api_cost" if basis == "task" else "hourCost"] for r in selected]
            if not costs or min(costs) >= high:
                continue
            q = np.array([scores[r["id"]] for r in selected])
            line, _ = fit_budget_frontier(costs, q, low, high)
            values = q - line.slope * np.log2(costs)
            order = np.argsort(-values, kind="stable")
            ids = [selected[i]["id"] for i in order[:2]]
            lead = round(float(values[order[0]] - values[order[1]]), 2) if len(ids) > 1 else None
            summaries.append(dict(label=label, basis=basis, ids=ids, lead=lead))
    return dict(errors=errors, trials=summaries)


def reconciliation(ranked):
    parts = []
    keys = ["Model", "Effort"]
    for name, file, identity in [
        ("Arena", "agent_arena.csv", "Model page"),
        ("Coding", "aa_coding_agents.csv", "Agent ID"),
    ]:
        source = pd.read_csv(DATA_DIR / file)
        joined = ranked[[*keys, "AA ID", "Snapshot"]].merge(
            source[[*keys, identity, "Snapshot"]].rename(
                columns={identity: "Source ID", "Snapshot": "Source date"}
            ),
            on=keys,
            how="outer",
            indicator=True,
            validate="1:1",
        )
        joined["Source"] = name
        joined["Status"] = (
            joined.pop("_merge")
            .map(dict(both="Matched", left_only="Uncovered", right_only="Unused"))
            .astype(str)
        )
        shared = set(ranked.Model) & set(source.Model)
        joined["Review"] = np.where(
            joined.Model.isin(shared) & joined.Status.ne("Matched"),
            "Check effort or missing run",
            np.where(joined.Status.eq("Unused"), "Outside cohort or renamed", ""),
        )
        parts.append(joined)
    return pd.concat(parts, ignore_index=True)


def endpoint_trials(data, observations):
    """Perturb one measured score, then recompute the entire transfer model."""
    if not {"CI Low", "CI High"}.issubset(observations):
        return
    for i, row in observations.iterrows():
        for field in ("CI Low", "CI High"):
            endpoint = row[field]
            if pd.isna(endpoint) or endpoint == row.Score:
                continue
            changed = observations.drop(columns=["CI Low", "CI High"]).copy()
            changed["Score"] = changed.Score.astype(float)
            changed.at[i, "Score"] = endpoint
            result = score_arena(data, changed)
            if not ((result.Model == row.Model) & (result.Effort == row.Effort)).any():
                continue
            yield f"{row.Model} {row.Effort} · {field} {endpoint:g}", result.set_index("AA ID").Arena


def stress_checks(market, data):
    """Fit full API markets once. The browser can then apply selected tiers and filters."""
    endpoints = []
    if market["arena"] or market["measured"]:
        endpoints = list(endpoint_trials(data, pd.read_csv(DATA_DIR / "agent_arena.csv")))
    for source in (market, market["arena"], market["measured"]):
        if not source:
            continue
        source["stress"] = {}
        for basis, limits in [("task", (BUDGET_LOW, BUDGET_HIGH)), ("hour", HOURLY_RANGE)]:
            key = "api_cost" if basis == "task" else "hourCost"
            rows = [r for r in source["records"] if key in r]
            if not rows:
                continue
            costs = np.array([r[key] for r in rows])
            quality = np.array([r["score"] for r in rows])
            ids = [r["id"] for r in rows]
            trials = []
            if source is not market:
                for label, scores in endpoints:
                    q = scores.loc[ids].to_numpy()
                    fit, _ = fit_budget_frontier(costs, q, *limits)
                    updates = {
                        id: round(float(y), 8)
                        for id, y, old in zip(ids, q, quality, strict=True)
                        if abs(y - old) > 1e-9
                    }
                    if updates:
                        trials.append(dict(label=label, slope=round(float(fit.slope), 8), scores=updates))
            if basis == "hour":
                for i, r in enumerate(rows):
                    for pct in (-20, -10, -5, 5, 10, 20):
                        changed = costs.copy()
                        changed[i] *= 1 + pct / 100
                        if min(changed) >= limits[1]:
                            continue
                        fit, _ = fit_budget_frontier(changed, quality, *limits)
                        trials.append(
                            dict(
                                label=f"{r['model']} {r['effort']} · rate {pct:+d}%",
                                slope=round(float(fit.slope), 8),
                                id=r["id"],
                                factor=1 + pct / 100,
                            )
                        )
            source["stress"][basis] = trials
