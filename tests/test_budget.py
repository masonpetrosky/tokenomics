"""Check AA normalization, exact log-budget weighting, and subscription parity."""

import gzip
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from tokenomics.frontier import fit_budget_frontier
from tokenomics.ranking import load_dataset, rank_settings
from tokenomics.snapshot import (
    BENCHMARKS,
    COSTS,
    TESTS,
    import_profiles,
    in_window,
    load_snapshot,
    main,
    save_snapshot,
    score_snapshot,
)
from tokenomics.subscriptions import SUBSIDY_PATH, TIERS, fit_tier, plan_pool


class BudgetFitTests(unittest.TestCase):
    def test_equal_log_intervals(self):
        # Over two doublings with a jump in the middle, continuous OLS gives
        # 3/4 of the jump per doubling. Regressing on step midpoints gives 1.
        fit, shares = fit_budget_frontier([1, 2, 4], [10, 20, 22], 1, 4)
        np.testing.assert_allclose(shares, [0.5, 0.5, 0])
        self.assertAlmostEqual(fit.slope, 7.5)
        self.assertAlmostEqual(fit.intercept, 7.5)

    def test_cheaper_models_can_cover_the_floor_and_ties_split_share(self):
        fit, shares = fit_budget_frontier([1, 0.05, 0.05, 1, 0.15, 11], [8, 4, 4, 7, 3, 10])
        np.testing.assert_allclose(shares, [0.5, 0.25, 0.25, 0, 0, 0])
        self.assertAlmostEqual(fit.intercept, 6)
        self.assertGreater(fit.slope, 0)

    def test_unserved_budgets_and_zero_width(self):
        fit, shares = fit_budget_frontier([0.4, 1, 1.2], [9, 8, 7])
        np.testing.assert_allclose(shares, [1, 0, 0])
        self.assertAlmostEqual(fit.slope, 0)
        self.assertAlmostEqual(fit.intercept, 9)
        for prices in ([10], [100], [], [0], [-1], [np.nan]):
            with self.assertRaises(ValueError):
                fit_budget_frontier(prices, [1] * len(prices))

    def test_new_extremes_cannot_move_an_unchanged_staircase(self):
        costs, scores = [0.08, 0.50, 5], [80, 100, 160]
        before, weights = fit_budget_frontier(costs, scores)
        after, changed = fit_budget_frontier([0.03, *costs, 20], [30, *scores, 160.01])
        np.testing.assert_allclose(changed, [0, *weights, 0])
        np.testing.assert_allclose(before.predict(costs), after.predict(costs))

    def test_continuous_fit_matches_an_independent_dense_grid(self):
        rng = np.random.default_rng(7)
        p = np.geomspace(0.01, 18, 50)
        q = rng.uniform(-10, 10, len(p)) + 15 * np.log2(p)
        fit, weights = fit_budget_frontier(p, q)
        x = np.linspace(np.log2(0.10), np.log2(10), 150001)
        x = (x[1:] + x[:-1]) / 2
        y = np.full_like(x, -np.inf)
        for price, quality in zip(p, q):
            y = np.where(2**x >= price, np.maximum(y, quality), y)
        np.testing.assert_allclose(np.polyfit(x, y, 1), [fit.slope, fit.intercept], atol=0.002)
        self.assertAlmostEqual(sum(weights), 1)


class SnapshotTests(unittest.TestCase):
    def test_age_limit(self):
        as_of = pd.Timestamp("2026-12-29")
        releases = pd.to_datetime(["2026-09-29", "2026-09-30", "2026-12-29", "2026-12-30"])
        self.assertEqual(in_window(releases, as_of).tolist(), [False, True, True, False])

    def test_export_recovers_individual_costs_and_native_briefcase(self):
        profile = {
            "id": "ok",
            "name": "Model",
            "release": {"name": "Model", "slug": "model"},
            "creator": {"name": "Creator"},
            "deprecated": False,
            "releaseDate": "2026-12-01",
            "briefcaseBreakdown": {"overall": {"elo": 1456}},
        }
        parts = []
        for i, (_, slug, field, weight, _) in enumerate(BENCHMARKS, start=1):
            profile[field] = 0.5
            parts.append({"slug": slug, "weight": weight, "weightedCostPerTask": weight * i})
        profile["intelligenceIndexCostPerTask"] = {
            "evaluations": parts,
            "cost": {"total": sum(e["weightedCostPerTask"] for e in parts)},
        }
        day = pd.Timestamp("2026-12-29")
        dropped = [
            dict(profile, id="old", releaseDate="2026-09-29"),
            dict(profile, id="bad", hleDiamond=None),
            dict(profile, id="retired", deprecated=True),
            dict(profile, id="missing", intelligenceIndexCostPerTask={}),
        ]
        with self.assertRaisesRegex(ValueError, "FrontierPhysics"):
            import_profiles([dict(profile, frontierphysics=50)], day)
        for invalid in [None, "false", "true", 0, 1]:
            with self.subTest(deprecated=invalid), self.assertRaisesRegex(ValueError, "deprecated"):
                import_profiles([profile, dict(profile, id="bad", deprecated=invalid)], day)
        with self.assertRaisesRegex(ValueError, "deprecated"):
            import_profiles([{k: v for k, v in profile.items() if k != "deprecated"}], day)
        from copy import deepcopy

        for field, value in [("weight", 0.15), ("slug", "renamed")]:
            changed = deepcopy(profile)
            changed["id"] = "changed"
            changed["intelligenceIndexCostPerTask"]["evaluations"][0][field] = value
            with self.assertRaisesRegex(ValueError, "Unexpected AA"):
                import_profiles([profile, changed], day)
        swapped = deepcopy(profile)
        first, second = swapped["intelligenceIndexCostPerTask"]["evaluations"][:2]
        for field in ("weight", "weightedCostPerTask"):
            first[field], second[field] = second[field], first[field]
        with self.assertRaisesRegex(ValueError, "Unexpected AA weight"):
            import_profiles([swapped], day)
        partial = deepcopy(profile)
        partial["id"] = "partial"
        partial["intelligenceIndexCostPerTask"]["evaluations"].pop()
        self.assertEqual(len(import_profiles([profile, partial], day)), 1)
        for missing in [{}, {"evaluations": []}]:
            other = dict(profile, id="changed", intelligenceIndexCostPerTask={"version": "6.0.0", **missing})
            for assumption in [None, "5.1.1"]:
                with self.assertRaisesRegex(ValueError, "version"):
                    import_profiles([profile, other], day, assume_version=assumption)
        anonymous = deepcopy(profile)
        for part in anonymous["intelligenceIndexCostPerTask"]["evaluations"]:
            del part["weight"]
        with self.assertRaisesRegex(ValueError, "Missing AA"):
            import_profiles([anonymous], day)
        from collections import Counter

        counts = Counter()
        self.assertEqual(len(import_profiles([anonymous], day, assume_version="5.1.1", counts=counts)), 1)
        self.assertEqual(counts["assumed"], 1)
        anonymous["intelligenceIndexCostPerTask"]["version"] = "v6.0"
        with self.assertRaisesRegex(ValueError, "version"):
            import_profiles([anonymous], day, assume_version="5.1.1")
        imported = import_profiles([profile, *dropped], day)
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "out.csv"
            for suffix, opener in [(".jsonl", open), (".jsonl.gz", gzip.open)]:
                feed = Path(tmp) / ("profiles" + suffix)
                with opener(feed, "wt", encoding="utf8") as stream:
                    stream.write(json.dumps(profile) + "\n")
                with (
                    patch("sys.argv", ["aa.py", str(feed), "--as-of", "2026-12-29"]),
                    patch(
                        "tokenomics.snapshot.save_snapshot",
                        side_effect=lambda frame, **kwargs: save_snapshot(frame, target, **kwargs),
                    ),
                    patch("builtins.print"),
                ):
                    main()
                pd.testing.assert_frame_equal(imported, load_snapshot(target), check_dtype=False)
                record = json.loads(next((Path(tmp) / "imports").rglob("*.json")).read_text())
                self.assertEqual(record["counts"]["verified via weights"], 1)
                self.assertEqual(len(record["input_sha256"]), 64)
            self.assertEqual(len(list((Path(tmp) / "imports").rglob("*.json"))), 2)
        self.assertEqual(imported["AA ID"].tolist(), ["ok"])
        self.assertEqual(imported["AA-Briefcase"].iloc[0], 1456)
        np.testing.assert_allclose(imported[COSTS].iloc[0], np.arange(1, 10))
        with self.assertRaises(ValueError):
            import_profiles([profile, profile], day)
        profile["intelligenceIndexCostPerTask"]["cost"]["total"] += 1
        with self.assertRaises(ValueError):
            import_profiles([profile], day)

    def test_reference_means_and_weights_recompute_on_every_pool(self):
        full = load_snapshot()
        for d in (full, full.iloc[1:].copy()):
            scored, refs = score_snapshot(d)
            prices = d[COSTS].to_numpy()
            y = d[TESTS].to_numpy()
            w = prices.mean(axis=0)
            np.testing.assert_allclose(w / w.sum(), refs.Weight)
            relative = y / y.mean(axis=0)
            i = TESTS.index("AA-Briefcase")
            relative[:, i] = 1 + (y[:, i] - y[:, i].mean()) / 1500
            np.testing.assert_allclose(100 * np.average(relative, axis=1, weights=w), scored.Score)
            np.testing.assert_allclose(prices.mean(axis=1), scored.Cost)
            self.assertAlmostEqual(scored.Score.mean(), 100)
        for bad in (np.nan, 0, -1, np.inf):
            with self.assertRaises(ValueError):
                score_snapshot(full.assign(**{COSTS[0]: bad}))

    def test_snapshot_and_plans(self):
        api, fit = rank_settings(load_dataset()[0])
        self.assertAlmostEqual(api["Budget Share"].sum(), 1)
        self.assertTrue((api.loc[~api.Pareto, "Budget Share"] == 0).all())
        self.assertTrue(api.Value.is_monotonic_decreasing)
        np.testing.assert_allclose(api.Value, api.Score - fit.slope * np.log2(api.Cost))
        rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
        plans = plan_pool(api, rules)
        extra = plan_pool(api, rules, include_extra=True)
        self.assertEqual(set(plans["AA ID"]), set(extra.loc[~extra.Additional, "AA ID"]))
        for tier in TIERS:
            df, line = fit_tier(plans, rules, tier)
            self.assertAlmostEqual(line.slope, fit.slope)
            self.assertAlmostEqual(df[df.Sub_Pareto].Sub_SAE.mean(), 0)
            np.testing.assert_allclose(df.Sub_Cost, df.Cost / df.Subsidy_Multiplier)
            np.testing.assert_allclose(df.Sub_Value, df.Score - fit.slope * np.log2(df.Sub_Cost))
            self.assertTrue(df.Sub_Value.is_monotonic_decreasing)
        if api.Snapshot.iloc[0] == "2026-12-29":
            self.assertEqual((len(api), int(api.Pareto.sum()), len(plans), len(extra)), (91, 13, 49, 58))
            self.assertAlmostEqual(fit.slope, 20.655534702090932)
            self.assertAlmostEqual(fit.intercept, 145.60783414216303)
            self.assertEqual(api.Model.iloc[0], "GPT-6.3 Astra")
            self.assertEqual(api.Effort.iloc[0], "medium")
            self.assertAlmostEqual(
                api.query("Model == 'GPT-6.3 Astra' and Effort == 'max'")["Budget Share"].iloc[0],
                0.059163,
                places=5,
            )
            self.assertAlmostEqual(df.Sub_Value.iloc[0], 283.83245, places=4)
