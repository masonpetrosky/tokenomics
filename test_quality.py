"""Regression checks for the workbook inputs, the fitted curve and the value rankings."""

import itertools
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

import analyze as api
from analyze_subscriptions import SUBSIDY_PATH, TIERS, fit_tier, match_subsidy
from frontier import compute_pareto_mask, fit_akaike_frontier, fit_s_curve, fit_saturating, fit_semilog


def efficient(cost, score):
    """Independent pairwise dominance check."""
    return np.array(
        [
            not any((c < x and s >= y) or (c <= x and s > y) for c, s in zip(cost, score))
            for x, y in zip(cost, score)
        ]
    )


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
        ours = self.df.set_index(self.df.Model + " (" + self.df.Effort + ")")[["Score", "Cost"]]
        # Final and Pareto hold pasted values. A mismatch there can mean they need pasting again.
        for sheet, rows in [("Scores Scaled", ours), ("Final", ours), ("Pareto", ours[self.pareto()])]:
            with self.subTest(sheet=sheet):
                theirs = self.published(sheet)
                self.assertEqual(set(theirs.index), set(rows.index))
                np.testing.assert_allclose(theirs.loc[rows.index], rows)

    def pareto(self):
        return compute_pareto_mask(self.df.Cost.to_numpy(), self.df.Score.to_numpy())

    def test_weights_follow_cost(self):
        scores, costs = api.load_benchmarks()
        weights = api.benchmark_weights(costs)
        self.assertAlmostEqual(weights.sum(), 1)
        np.testing.assert_allclose(weights, costs.sum() / costs.to_numpy().sum())
        # A setting that is average on every benchmark scores exactly 1.
        self.assertAlmostEqual(self.df.Score.mean(), 1)
        self.assertEqual(scores.shape, (54, 9))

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
                with pd.ExcelWriter(path) as writer:
                    scores.to_excel(writer, sheet_name="Score", index=False)
                    costs.to_excel(writer, sheet_name="Total Cost", index=False)
                return api.load_dataset(path)

            self.assertEqual(load(good, good).Effort.tolist(), ["low", "high"])
            for scores, costs in [
                (gap, good),
                (good, gap),
                (repeat, repeat),
                (good, reordered),
                (good, free),
            ]:
                with self.assertRaises(ValueError):
                    load(scores, costs)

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
        self.assertEqual((len(r), r.Pareto.sum()), (54, 18))
        np.testing.assert_array_equal(r.Pareto, efficient(r.Cost, r.Score))
        # API value is the distance from a straight line in log cost through the efficient settings.
        slope, start = np.polyfit(np.log(r.Cost[r.Pareto]), r.Score[r.Pareto], 1)
        expected = start + slope * np.log(r.Cost)
        np.testing.assert_allclose(self.fit.predict(r.Cost.to_numpy()), expected)
        np.testing.assert_allclose(r["Expected Score"], expected)
        np.testing.assert_allclose(r["Score Above Expected"], r.Score - expected)
        self.assertTrue(r["Score Above Expected"].is_monotonic_decreasing)
        self.assertEqual(r.Model.head(2).tolist(), ["Claude Opus 5.6"] * 2)
        self.assertEqual(r.Effort.head(2).tolist(), ["low", "medium"])
        self.assertAlmostEqual(r["Score Above Expected"].iloc[0], 0.1208, places=3)
        self.assertAlmostEqual(r["Score Above Expected"].iloc[1], 0.1005, places=3)
        self.assertCountEqual(r[r.Pareto & (r.PGrp == "Muse")].Effort, ["high", "xhigh", "max"])

    def test_efforts_are_ranked_within_each_model(self):
        efforts = api.rank_efforts(self.ranked)
        self.assertEqual(len(efforts), 54)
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
        self.assertAlmostEqual(best["Score Above Expected"]["Claude Opus 5.6"], 0.0142, places=3)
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

    def test_each_price_uses_the_right_curve(self):
        # If new data breaks this, reconsider the curve and update Curve fit in README.md.
        curves = (fit_semilog, fit_saturating, fit_akaike_frontier)
        line, saturating, average = (api.unseen_model_error(self.ranked, f) for f in curves)
        self.assertLess(line, min(saturating, average))
        self.assertLess(line, 1.5 * self.fit.rmse)
        df = self.ranked.assign(API_Rank=self.ranked.Rank)
        for tier in TIERS:
            with self.subTest(tier=tier):
                ranked, fit = fit_tier(df, self.rules, tier)
                self.assertEqual((fit.kind, fit.k_reg), ("saturating", 2))
                line, saturating, average = (
                    api.unseen_model_error(ranked, f, subscription=True) for f in curves
                )
                self.assertLess(saturating, line)
                # The average may miss by slightly less, but it is overfit: its miss grows far
                # more between the settings it was fitted to and the models it hasn't seen.
                self.assertLess(saturating, average + 0.03)
                self.assertLess(saturating, 1.5 * fit.rmse)
                efficient_rows = ranked[ranked.Sub_Pareto].sort_values("Sub_Cost")
                overfit = fit_akaike_frontier(
                    efficient_rows.Sub_Cost.to_numpy(), efficient_rows.Score.to_numpy()
                )
                self.assertGreater(average, 1.5 * overfit.rmse)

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
                np.testing.assert_allclose(
                    ranked.Sub_SAE, ranked.Score - fit.predict(ranked.Sub_Cost.to_numpy())
                )
                self.assertTrue(ranked.Sub_SAE.is_monotonic_decreasing)
                self.assertEqual((ranked.Model.iloc[0], ranked.Effort.iloc[0]), leaders[tier])
                grid = np.geomspace(ranked.Sub_Cost.min(), ranked.Sub_Cost.max(), 500)
                self.assertTrue((np.diff(fit.predict(grid)) > 0).all())


if __name__ == "__main__":
    unittest.main()
