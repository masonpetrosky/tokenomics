"""Regression checks for score inputs, holdouts and point-estimate value rankings."""

import itertools
import unittest

import numpy as np
import pandas as pd

import analyze as api
from analyze_subscriptions import SUBSIDY_PATH, TIERS, fit_tier, match_subsidy
from frontier import compute_pareto_mask


def efficient(cost, score):
    """Independent pairwise dominance check."""
    return np.array(
        [
            not any((c < x and s >= y) or (c <= x and s > y) for c, s in zip(cost, score))
            for x, y in zip(cost, score)
        ]
    )


class PointEstimates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = api.load_merged_dataset()
        cls.df, cls.model = api.fit_imputation_model(cls.raw, verbose=False)
        cls.cohort, cls.cutoff = api.active_cohort(cls.df)
        cls.ranked, cls.fit = api.rank_settings(cls.cohort)

    def test_only_two_score_inputs(self):
        expected = (self.raw.Analytical_Quality_Elo + self.raw.Presentation_Elo) / 2
        np.testing.assert_allclose(self.df.Pairwise_Elo_Avg, expected)
        self.assertEqual(
            set(self.raw),
            {
                "Model",
                "Effort",
                "Arena Cost",
                "Arena Score",
                "AA Cost",
                "Analytical_Quality_Elo",
                "Presentation_Elo",
            },
        )
        self.assertAlmostEqual(self.model.beta_score, 0.2854, places=4)
        self.assertAlmostEqual(self.model.beta_cost, 0.9188, places=4)

    def test_preserve_reports(self):
        for col, label in [("Arena Score", "Source"), ("Arena Cost", "Cost Source")]:
            measured = self.raw[col].notna()
            np.testing.assert_array_equal(self.df.loc[measured, col], self.raw.loc[measured, col])
            np.testing.assert_array_equal(self.df[label].eq("Observed"), measured)
            self.assertTrue(np.isfinite(self.df[col]).all())
        self.assertTrue((self.df["Arena Cost"] > 0).all())

    def test_anchor_selection(self):
        x, y = np.array([20, 10]), np.array([1600, 1500])
        self.assertEqual(api._estimate(15, x, y, 3), (1550, "Interpolated"))
        self.assertEqual(api._estimate(7, x, y, 3), (1491, "Extrapolated"))
        self.assertEqual(api._estimate(27, x, y, 3), (1621, "Extrapolated"))
        with self.assertRaises(ValueError):
            api._estimate(np.nan, x, y, 3)
        entry = self.df.set_index(["Model", "Effort"]).loc[("GPT-6.3 Astra", "persistent")]
        self.assertEqual(entry.Source, "Interpolated")
        self.assertEqual(entry["Cost Source"], "Extrapolated")

    def test_held_out_score_does_not_enter_prediction(self):
        holdouts = api.run_imputation_loocv(self.raw)
        self.assertAlmostEqual(float(np.sqrt((holdouts.Error**2).mean())), 24.43, places=2)
        row = holdouts.iloc[0]
        altered = self.raw.copy()
        altered.loc[(altered.Model == row.Model) & (altered.Effort == row.Effort), "Arena Score"] += 10
        changed = api.run_imputation_loocv(altered).iloc[0]
        self.assertEqual(changed.Prediction, row.Prediction)
        self.assertAlmostEqual(changed.Error, row.Error - 10)

    def test_direct_same_model_estimates(self):
        # The measured snapshot has increasing standard effort scores. Check
        # the original inputs separately so future reversals remain visible.
        steps = ["low", "medium", "high", "xhigh", "max"]
        fable = self.df[self.df.Model.eq("Claude Fable 5.2")].set_index("Effort").loc[steps]
        self.assertEqual(fable.Pairwise_Elo_Avg.tolist(), [1604, 1652.5, 1720, 1781, 1846.5])
        for level in steps[:-1]:
            expected = 1433 + self.model.beta_score * (fable.Pairwise_Elo_Avg[level] - 1846.5)
            self.assertAlmostEqual(fable.loc[level, "Arena Score"], expected)
        self.assertTrue(self.ranked[self.ranked.Model.eq("Claude Fable 5.2")].Pareto.all())

    def test_membership_under_ties(self):
        # Identical points share membership. Either strictly cheaper or
        # strictly better suffices if the other dimension is equal.
        cost = np.array([2, 1, 3, 2, 1, 3])
        score = np.array([10, 10, 12, 9, 10, 11])
        for order in itertools.permutations(range(len(cost))):
            c, y = cost[list(order)], score[list(order)]
            np.testing.assert_array_equal(compute_pareto_mask(c, y), efficient(c, y))

    def test_api_ranking(self):
        r = self.ranked
        self.assertAlmostEqual(self.cutoff, 1192.176, places=3)
        self.assertFalse(r.Model.isin(api.SUPERSEDED_MODELS).any())
        self.assertEqual((len(r), r.Pareto.sum()), (32, 11))
        np.testing.assert_array_equal(r.Pareto, efficient(r["Arena Cost"], r["Arena Score"]))
        expected = self.fit.predict(r["Arena Cost"].to_numpy())
        np.testing.assert_allclose(r["Expected Score"], expected)
        np.testing.assert_allclose(r["Score Above Expected"], r["Arena Score"] - expected)
        self.assertTrue(r["Score Above Expected"].is_monotonic_decreasing)
        self.assertEqual(list(r.Effort.head(2)), ["low", "medium"])
        self.assertAlmostEqual(r.iloc[0]["Score Above Expected"], 48.76, places=2)
        self.assertAlmostEqual(r.iloc[1]["Score Above Expected"], 48.59, places=2)

    def test_all_subscription_tiers(self):
        rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
        df = self.ranked.copy()
        df["API_Rank_3P"] = df.Rank
        for tier in TIERS:
            ranked, fit = fit_tier(df, rules, tier)
            multipliers = [match_subsidy(m, rules)[f"Sub_Mult_{tier}"] for m in ranked.Model]
            np.testing.assert_allclose(ranked.Sub_Cost, ranked["Arena Cost"] / multipliers)
            np.testing.assert_array_equal(
                ranked.Sub_Pareto, efficient(ranked.Sub_Cost, ranked["Arena Score"])
            )
            np.testing.assert_allclose(
                ranked.Sub_SAE, ranked["Arena Score"] - fit.predict(ranked.Sub_Cost.to_numpy())
            )
            self.assertTrue(ranked.Sub_SAE.is_monotonic_decreasing)
            self.assertEqual(ranked.Model.iloc[0], "Claude Opus 5.5" if tier == 20 else "GPT-6.3 Astra")


if __name__ == "__main__":
    unittest.main()
