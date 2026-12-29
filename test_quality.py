"""Regression checks for the workbook inputs, the fitted line and the value rankings."""

import itertools
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

import analyze as api
import arena
from analyze_subscriptions import SUBSIDY_PATH, TIERS, fit_tier, match_subsidy
from frontier import (
    compute_pareto_mask,
    fit_akaike_frontier,
    fit_s_curve,
    fit_saturating,
    fit_semilog,
)


def efficient(cost, score):
    """Independent pairwise dominance check."""
    return np.array(
        [
            not any((c < x and s >= y) or (c <= x and s > y) for c, s in zip(cost, score))
            for x, y in zip(cost, score)
        ]
    )


def save_workbook(path, scores, costs):
    """Write the two raw sheets that the build reads."""
    with pd.ExcelWriter(path) as writer:
        scores.to_excel(writer, sheet_name="Score", index=False)
        costs.to_excel(writer, sheet_name="Total Cost", index=False)


class BenchmarkRankings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = api.load_dataset()
        cls.ranked, cls.fit = api.rank_settings(cls.df)
        cls.rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")

    def published(self, sheet):
        """Read the workbook's own results, indexed like the raw sheets."""
        frame = pd.read_excel(api.DATA_PATH, sheet_name=sheet).dropna(subset="Model")
        return frame.set_index("Model")[["Score", "Cost"]]

    def test_composite_matches_workbook(self):
        # The workbook averages over every setting it lists, so compare before any are left out.
        scores, costs = api.load_benchmarks(include_all=True)
        ours = pd.DataFrame(
            {
                "Score": (scores / scores.mean()) @ api.benchmark_weights(costs),
                "Cost": costs.sum(axis=1),
            }
        )
        pareto = compute_pareto_mask(ours.Cost, ours.Score)
        # Final and Pareto hold pasted values. A mismatch there can mean they need pasting again.
        for sheet, rows in [("Scores Scaled", ours), ("Final", ours), ("Pareto", ours[pareto])]:
            with self.subTest(sheet=sheet):
                theirs = self.published(sheet)
                self.assertEqual(set(theirs.index), set(rows.index))
                np.testing.assert_allclose(theirs.loc[rows.index], rows)

    def test_age_limit(self):
        # Released on September 22, so it turns three months old on December 22.
        luna = pd.Series(["GPT-6 Luna"])
        self.assertTrue(api.within_age_limit(luna, pd.Timestamp("2026-12-21")).all())
        self.assertFalse(api.within_age_limit(luna, pd.Timestamp("2026-12-22")).any())
        self.assertTrue(api.within_age_limit(self.df.Model).all())
        with self.assertRaisesRegex(ValueError, "release date for A 1"):
            api.within_age_limit(pd.Series(["A 1"]))

    def test_aa_dominance_only_affects_reference_means_and_weights(self):
        scores, costs = api.load_benchmarks(include_all=True)
        total = costs.sum(axis=1)
        dominated = [
            b
            for b in scores.index
            if any(
                total[a] <= total[b]
                and (scores.loc[a] >= scores.loc[b]).all()
                and (total[a] < total[b] or (scores.loc[a] > scores.loc[b]).any())
                for a in scores.index
            )
        ]
        self.assertEqual(len(dominated), 12)
        kept = ~scores.index.isin(dominated)
        settings = self.df.Model + " (" + self.df.Effort + ")"
        self.assertEqual(settings.tolist(), scores.index.tolist())
        self.assertEqual(api.load_benchmarks()[0].index.tolist(), scores.index[kept].tolist())
        composite = (scores / scores[kept].mean()) @ api.benchmark_weights(costs[kept])
        np.testing.assert_allclose(self.df["AA Composite"], composite)
        np.testing.assert_allclose(self.df["AA Cost"], total)
        self.assertEqual(
            set(settings[~kept & self.df.Source.eq("Measured")]),
            {"GPT-6.1 Terra (max)", "Gemini 4 Carbon (high)", "Claude Haiku 5.5 (high)"},
        )

    def test_what_counts_as_dominated(self):
        names = ["Muse Ember 1.1 (low)", "Muse Ember 1.1 (high)", "GPT-6.2 Sol (low)", "GPT-6.2 Sol (high)"]
        scores = pd.DataFrame({"Model": names, "X": [5, 5, 4, 9], "Y": [5, 5, 5, 4]})
        costs = pd.DataFrame({"Model": names, "X": [1, 1, 1, 2], "Y": [2, 2, 2, 3]})
        # Identical settings both stay, and so does a dearer one that wins on any benchmark. Sol low
        # goes: it costs the same as Muse, ties it on Y and loses on X.
        left = ["Muse Ember 1.1 (low)", "Muse Ember 1.1 (high)", "GPT-6.2 Sol (high)"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "book.xlsx"
            save_workbook(path, scores, costs)
            self.assertEqual(api.load_benchmarks(path)[0].index.tolist(), left)
            # Averages (19/3 and 14/3) and weights (4/11 and 7/11) come only from the settings left.
            muse = api.effort_features(path)["AA Composite"].iloc[0]
            self.assertAlmostEqual(muse, 5 / (19 / 3) * 4 / 11 + 5 / (14 / 3) * 7 / 11)
            # A model past the age limit isn't a choice, so it can't push out a recent one.
            save_workbook(
                path,
                pd.concat([scores, pd.DataFrame({"Model": ["GPT-6 Luna (low)"], "X": [10], "Y": [10]})]),
                pd.concat([costs, pd.DataFrame({"Model": ["GPT-6 Luna (low)"], "X": [0.1], "Y": [0.1]})]),
            )
            self.assertEqual(api.load_benchmarks(path)[0].index.tolist(), left)

    def test_weights_follow_cost(self):
        scores, costs = api.load_benchmarks()
        weights = api.benchmark_weights(costs)
        self.assertAlmostEqual(weights.sum(), 1)
        np.testing.assert_allclose(weights, costs.sum() / costs.to_numpy().sum())
        # A setting that is average on every benchmark scores exactly 1.
        self.assertAlmostEqual(((scores / scores.mean()) @ weights).mean(), 1)
        self.assertEqual(scores.shape, (37, 9))

    def test_incomplete_workbooks_are_rejected(self):
        good = pd.DataFrame(
            {"Model": ["A 1 (low)", "A 1 (high)", "Average"], "X": [1, 2, 1.5], "Y": [3, 4, 3.5]}
        )
        gap, repeat, reordered, free = (good.copy() for _ in range(4))
        gap.loc[0, "X"] = np.nan
        repeat.loc[1, "Model"] = "A 1 (low)"
        reordered = reordered.iloc[[1, 0, 2]]
        free.loc[0, "Y"] = 0
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "book.xlsx"

            def load(scores, costs):
                save_workbook(path, scores, costs)
                return api.load_benchmarks(path, include_all=True)[0]

            self.assertEqual(
                load(good, good).index.str.extract(api.SETTING_PATTERN).Effort.tolist(), ["low", "high"]
            )
            for scores, costs in [
                (gap, good),
                (good, gap),
                (repeat, repeat),
                (good, reordered),
                (good, free),
            ]:
                with self.assertRaises(ValueError):
                    load(scores, costs)

    def test_exact_arena_matches_and_preliminary_flags(self):
        obs = arena.read_measurements(api.RESULTS_DATE).set_index(arena.KEYS).sort_index()
        measured = api.measured_only(self.df).set_index(arena.KEYS).sort_index()
        self.assertEqual((len(obs), self.df.Model.nunique()), (13, 11))
        pd.testing.assert_index_equal(obs.index, measured.index)
        for col in ("Score", "Cost", "CI Low", "CI High", "Preliminary"):
            np.testing.assert_array_equal(measured[col], obs[col])
        self.assertEqual(obs.loc[("Claude Opus 5.6", "high"), "Score"], 1380)
        self.assertEqual(obs.loc[("GPT-6.3 Astra", "medium"), "Cost"], 0.80)
        self.assertEqual(
            self.df.Source.value_counts().to_dict(), {"Measured": 13, "Interpolated": 4, "Extrapolated": 32}
        )
        self.assertTrue(self.df.Source.equals(self.df["Cost Source"]))
        self.assertTrue(self.df[self.df.Source != "Measured"]["CI Low"].isna().all())
        self.assertTrue(self.df.Preliminary.equals(self.df.Model.isin(["Gemini Helium", "Muse Ember 1.1"])))

    def test_within_model_slopes_and_effort_scaling(self):
        df = self.df.set_index(arena.KEYS)
        dx, dy, lx, ly = [], [], [], []
        for model in ["GPT-6.3 Astra", "GPT-6.1 Terra"]:
            lo, hi = df.loc[model, "medium"], df.loc[model, "max"]
            dx.append(hi["AA Composite"] - lo["AA Composite"])
            dy.append(hi.Score - lo.Score)
            lx.append(np.log(hi["AA Cost"] / lo["AA Cost"]))
            ly.append(np.log(hi.Cost / lo.Cost))
            for effort in ("high", "xhigh"):
                row = df.loc[model, effort]
                self.assertEqual(row.Source, "Interpolated")
                self.assertAlmostEqual(
                    row.Score, lo.Score + dy[-1] * (row["AA Composite"] - lo["AA Composite"]) / dx[-1]
                )
                self.assertAlmostEqual(
                    row.Cost, lo.Cost * (row["AA Cost"] / lo["AA Cost"]) ** (ly[-1] / lx[-1])
                )
        slopes = arena.calibrate(api.measured_only(self.df))
        self.assertAlmostEqual(slopes.score, np.dot(dx, dy) / np.dot(dx, dx))
        self.assertAlmostEqual(slopes.cost, np.dot(lx, ly) / np.dot(lx, lx))
        for model, target, anchor in [
            ("Claude Opus 5.6", "max", "high"),
            ("Claude Sonnet 5.6", "medium", "max"),
            ("GPT-6.3 Astra", "low", "medium"),
        ]:
            a, b = df.loc[model, anchor], df.loc[model, target]
            self.assertEqual(b.Source, "Extrapolated")
            self.assertAlmostEqual(b.Score, a.Score + slopes.score * (b["AA Composite"] - a["AA Composite"]))
            self.assertAlmostEqual(b.Cost, a.Cost * (b["AA Cost"] / a["AA Cost"]) ** slopes.cost)

    def test_validation_excludes_the_model_from_calibration(self):
        measured = api.measured_only(self.df)
        checks = arena.check_extrapolation(measured)
        self.assertEqual(checks.Model.tolist(), ["GPT-6.1 Terra", "GPT-6.3 Astra"])
        np.testing.assert_allclose(checks["Score Error"], [58.0243, -38.6756], atol=0.0001)
        # Changing the held-out point must leave its own prediction untouched.
        measured.loc[(measured.Model == "GPT-6.3 Astra") & (measured.Effort == "max"), "Score"] += 50
        changed = arena.check_extrapolation(measured)
        self.assertEqual(changed["Predicted Score"][1], checks["Predicted Score"][1])
        self.assertNotEqual(changed["Predicted Score"][0], checks["Predicted Score"][0])

    def test_estimates_are_anchored_and_replaced_independently(self):
        features = api.effort_features()
        obs = arena.read_measurements(api.RESULTS_DATE)
        slopes = arena.calibrate(api.measured_only(self.df))
        with self.assertRaisesRegex(ValueError, "same-model"):
            arena.scale_efforts(features, obs[obs.Model != "Claude Sonnet 5.6"])
        with self.assertRaisesRegex(ValueError, "within-model"):
            arena.scale_efforts(features, obs.drop_duplicates("Model"))
        with self.assertRaisesRegex(ValueError, "date"):
            arena.read_measurements(pd.Timestamp("2026-12-27"))
        with self.assertRaises(ValueError):
            arena.scale_efforts(features, pd.concat([obs, obs.iloc[[0]]]))
        # The score is bracketed, but the price is outside both anchors.
        target = features.Model.eq("GPT-6.3 Astra") & features.Effort.eq("high")
        features.loc[target, "AA Cost"] = 10000
        r = arena.scale_efforts(features, obs, slopes)[0].loc[target].iloc[0]
        self.assertEqual((r.Source, r["Cost Source"]), ("Interpolated", "Extrapolated"))
        new = obs.iloc[[0]].assign(Model="GPT-6.3 Astra", Effort="high", Score=1360, Cost=4.10)
        updated, _ = arena.scale_efforts(features, pd.concat([obs, new]))
        r = updated.loc[target].iloc[0]
        self.assertEqual((r.Source, r["Cost Source"], r.Score, r.Cost), ("Measured", "Measured", 1360, 4.10))

    def test_membership_under_ties(self):
        # Identical points share membership. Either strictly cheaper or
        # strictly better suffices if the other dimension is equal.
        cost = np.array([2, 1, 3, 2, 1, 3])
        score = np.array([10, 10, 12, 9, 10, 11])
        for order in itertools.permutations(range(len(cost))):
            c, y = cost[list(order)], score[list(order)]
            np.testing.assert_array_equal(compute_pareto_mask(c, y), efficient(c, y))

    def test_s_curve_recovers_known_shape(self):
        cost = np.geomspace(5, 8000, 15)
        score = 0.1 + 1.5 / (1 + (220 / cost) ** 1.2)
        fit = fit_s_curve(cost, score)
        np.testing.assert_allclose(fit.params, (0.1, 1.5, 220, 1.2), rtol=1e-4)
        np.testing.assert_allclose(fit.predict(cost), score, atol=1e-7)
        # Too few points to support four parameters, so the simplest curve carries the weight.
        small = fit_akaike_frontier(cost[:6], score[:6])
        self.assertEqual(small.best.kind, "semilog")

    def test_saturating_curve_recovers_known_shape(self):
        cost = np.geomspace(0.2, 140, 13)
        fit = fit_saturating(cost, 1.7 * cost / (cost + 6))
        np.testing.assert_allclose(fit.params, (1.7, 6), rtol=1e-6)
        np.testing.assert_allclose(fit.predict([0, 6]), (0, 0.85), atol=1e-6)

    def test_api_ranking(self):
        r = self.ranked
        self.assertEqual((len(r), r.Pareto.sum()), (49, 23))
        np.testing.assert_array_equal(r.Pareto, efficient(r.Cost, r.Score))
        # API value is the distance from a straight line in log cost through the efficient settings.
        slope, start = np.polyfit(np.log(r.Cost[r.Pareto]), r.Score[r.Pareto], 1)
        expected = start + slope * np.log(r.Cost)
        np.testing.assert_allclose(self.fit.predict(r.Cost.to_numpy()), expected)
        np.testing.assert_allclose(r["Expected Score"], expected)
        np.testing.assert_allclose(r["Score Above Expected"], r.Score - expected)
        self.assertTrue(r["Score Above Expected"].is_monotonic_decreasing)
        self.assertEqual(r.Model.head(3).tolist(), ["Claude Sonnet 5.6"] * 3)
        self.assertEqual(r.Effort.head(3).tolist(), ["medium", "high", "low"])
        self.assertAlmostEqual(r["Score Above Expected"].iloc[0], 47.815, places=3)
        self.assertCountEqual(r[r.Pareto & (r.PGrp == "Muse")].Effort, ["high", "xhigh", "max"])

    def test_measured_only_refits_api_and_every_plan(self):
        subset = api.measured_only(self.df)
        api_only, _ = api.rank_settings(subset)
        self.assertEqual(
            (api_only.Pareto.sum(), api_only.Model[0], api_only.Effort[0]), (8, "GPT-6.3 Astra", "medium")
        )
        self.assertAlmostEqual(api_only["Score Above Expected"][0], 34.058, places=3)
        self.assertFalse(api.measured_only(self.ranked).Pareto.iloc[0])
        plans = [fit_tier(api_only.assign(API_Rank=api_only.Rank), self.rules, tier)[0] for tier in TIERS]
        for r in [api_only, *plans]:
            self.assertEqual(len(r), 13)
            cost, value, pareto = (
                (r.Sub_Cost, r.Sub_SAE, r.Sub_Pareto)
                if "Sub_Cost" in r
                else (r.Cost, r["Score Above Expected"], r.Pareto)
            )
            mask = efficient(cost, r.Score)
            np.testing.assert_array_equal(mask, pareto)
            b, a = np.polyfit(np.log(cost[mask]), r.Score[mask], 1)
            np.testing.assert_allclose(value, r.Score - a - b * np.log(cost), atol=1e-10)
            if "Sub_Cost" in r:
                self.assertEqual((r.Model[0], r.Effort[0]), ("Claude Opus 5.6", "high"))

    def test_efforts_are_ranked_within_each_model(self):
        efforts = api.rank_efforts(self.ranked)
        self.assertEqual(len(efforts), 49)
        for model, group in efforts.groupby("Model"):
            with self.subTest(model=model):
                slope, start = np.polyfit(np.log(group.Cost), group.Score, 1)
                value = group.Score - start - slope * np.log(group.Cost)
                np.testing.assert_allclose(group["Score Above Expected"], value, atol=1e-12)
                np.testing.assert_allclose(group["Score per Doubling"], slope * np.log(2))
                self.assertTrue(group["Score Above Expected"].is_monotonic_decreasing)
                self.assertEqual(group["Effort Rank"].tolist(), list(range(1, len(group) + 1)))
        best = efforts[efforts["Effort Rank"] == 1].set_index("Model")
        self.assertEqual(best.Effort["Claude Opus 5.6"], "high")
        self.assertEqual(best.Effort["Claude Sonnet 5.6"], "high")
        # A subsidy applies to all of a model's efforts, so plan prices rank them the same way.
        for tier in TIERS:
            multiples = [match_subsidy(m, self.rules)[f"Sub_Mult_{tier}"] for m in self.ranked.Model]
            plan = api.rank_efforts(self.ranked.assign(Cost=self.ranked.Cost / multiples))
            self.assertEqual(plan.Effort.tolist(), efforts.Effort.tolist())
            np.testing.assert_allclose(
                plan["Score Above Expected"], efforts["Score Above Expected"], atol=1e-12
            )

    def test_efforts_that_a_line_cannot_rank(self):
        data = pd.DataFrame(
            {"Model": ["A"] * 3 + ["B"] * 2, "Cost": [1, 2, 4, 1, 2], "Score": [1, 3, 4, 1, 2]}
        )
        self.assertEqual(api.rank_efforts(data).Model.unique().tolist(), ["A"])
        with self.assertRaises(ValueError):
            api.rank_efforts(data.assign(Score=-data.Score))

    def test_best_value_ranges(self):
        ranges = api.best_value_ranges(self.ranked)
        # Together the ranges cover every possible charge exactly once, from the dearest setting down.
        self.assertEqual((ranges.From.iloc[-1], ranges.To.iloc[0]), (0, np.inf))
        np.testing.assert_allclose(ranges.From.iloc[:-1], ranges.To.iloc[1:])
        for charge in np.linspace(0.01, 100, 100):
            left = self.ranked.Score - charge * np.log2(self.ranked.Cost)
            best = self.ranked.loc[left.idxmax()]
            row = ranges[(ranges.From < charge) & (charge < ranges.To)].iloc[0]
            self.assertEqual((row.Model, row.Effort), (best.Model, best.Effort))

    def test_frontier_and_sensitivity_to_cost(self):
        # If new data breaks this, reconsider the line and update Curve fit in README.md.
        line = api.unseen_model_error(self.ranked, fit_semilog)
        for other in (fit_s_curve, fit_saturating, fit_akaike_frontier):
            self.assertLess(line, api.unseen_model_error(self.ranked, other))
        df = self.ranked.assign(API_Rank=self.ranked.Rank)
        plans = [(*fit_tier(df, self.rules, tier), tier) for tier in TIERS]
        for ranked, fit, tier in [(self.ranked, self.fit, None), *plans]:
            self.assertEqual((fit.kind, fit.k_reg), ("semilog", 2))
            # Confirm the fitted charge selects the reported winner. At $20 a 10% change can flip it.
            charge = fit.params[1] * np.log(2)
            ranges = api.best_value_ranges(ranked, subscription=tier is not None).set_index(
                ["Model", "Effort"]
            )
            leader = ranges.loc[(ranked.Model.iloc[0], ranked.Effort.iloc[0])]
            self.assertLess(leader.From, charge)
            self.assertGreater(leader.To, charge)
            if tier == 20:
                self.assertGreater(leader.From, charge * 0.9)
            else:
                self.assertLess(leader.From, charge * 0.9)
                self.assertGreater(leader.To, charge * 1.1)

    def test_all_subscription_tiers(self):
        df = self.ranked.copy()
        df["API_Rank"] = df.Rank
        leaders = {
            20: ("Claude Opus 5.6", "low"),
            100: ("Claude Opus 5.6", "low"),
            200: ("Claude Opus 5.6", "low"),
        }
        for tier in TIERS:
            with self.subTest(tier=tier):
                ranked, fit = fit_tier(df, self.rules, tier)
                multipliers = [match_subsidy(m, self.rules)[f"Sub_Mult_{tier}"] for m in ranked.Model]
                np.testing.assert_allclose(ranked.Sub_Cost, ranked.Cost / multipliers)
                np.testing.assert_array_equal(ranked.Sub_Pareto, efficient(ranked.Sub_Cost, ranked.Score))
                rows = ranked[ranked.Sub_Pareto]
                slope, start = np.polyfit(np.log(rows.Sub_Cost), rows.Score, 1)
                np.testing.assert_allclose(
                    ranked.Sub_SAE, ranked.Score - start - slope * np.log(ranked.Sub_Cost), atol=1e-12
                )
                self.assertTrue(ranked.Sub_SAE.is_monotonic_decreasing)
                self.assertEqual((ranked.Model.iloc[0], ranked.Effort.iloc[0]), leaders[tier])
                grid = np.geomspace(ranked.Sub_Cost.min(), ranked.Sub_Cost.max(), 500)
                self.assertTrue((np.diff(fit.predict(grid)) > 0).all())


if __name__ == "__main__":
    unittest.main()
