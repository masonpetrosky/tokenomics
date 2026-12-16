"""Regression checks for effort ordering, source integrity, and simulation accounting."""

import unittest

import numpy as np
import pandas as pd
from scipy.optimize import isotonic_regression

import analyze as api
from frontier import compute_pareto_mask
from quality import STANDARD_EFFORT, _isotonic, attach_intervals, order_quality


class QualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = api.load_merged_dataset()
        cls.df, cls.model = api.fit_imputation_model(cls.raw, verbose=False)
        cls.free, cls.costs = api.generate_mi_draws(cls.model, 1000, ordered=False)
        cls.draws, cls.paired_costs = api.generate_mi_draws(cls.model, 1000)

    def test_score_input(self):
        expected = (self.raw.Analytical_Quality_Elo + self.raw.Presentation_Elo) / 2
        np.testing.assert_allclose(self.model.quality.features, expected)
        seen = self.raw["Arena Score"].notna()
        np.testing.assert_array_equal(self.df.loc[seen, "Arena Score"], self.raw.loc[seen, "Arena Score"])
        np.testing.assert_array_equal(self.raw["Arena Score"], self.model.quality.reports)
        self.assertTrue(self.raw.loc[~seen, "Arena_SE"].isna().all())
        self.assertTrue((self.raw.loc[seen, "Arena_SE"] > 0).all())
        self.assertTrue((self.draws[:, seen].std(axis=0) > 0).all())
        np.testing.assert_allclose(self.costs[:, seen], np.broadcast_to(
            self.raw.loc[seen, "Arena Cost"], self.costs[:, seen].shape))

    def test_interval_mismatch_is_fatal(self):
        inputs = self.raw[["Model", "Effort", "Arena Score"]]
        ci = pd.read_csv(api.INTERVAL_PATH)
        with self.assertRaises(ValueError):
            attach_intervals(inputs, ci.iloc[1:])
        ci.loc[0, "Reported"] += 1
        with self.assertRaises(ValueError):
            attach_intervals(inputs, ci)

    def test_all_ladders_and_special_efforts(self):
        # Derive ladders independently. Include superseded and below-cutoff rows.
        standard = self.df.Effort.isin(STANDARD_EFFORT)
        for _, rows in self.df[standard].groupby("Model"):
            ids = rows.Effort.map(STANDARD_EFFORT.index).sort_values().index
            self.assertTrue((np.diff(self.draws[:, ids], axis=1) >= 0).all())
        np.testing.assert_array_equal(self.draws[:, ~standard], self.free[:, ~standard])
        np.testing.assert_array_equal(self.costs, self.paired_costs)
        np.testing.assert_array_equal(self.draws, order_quality(self.free, self.model.quality))
        np.testing.assert_array_equal(self.draws, order_quality(self.draws, self.model.quality))

    def test_projection_matches_scipy(self):
        rng = np.random.default_rng(5)
        for n in range(1, 6):
            values = rng.normal(size=(70, n))
            expected = np.stack([isotonic_regression(row).x for row in values])
            np.testing.assert_allclose(_isotonic(values), expected)

    def test_measured_anchors_take_priority(self):
        ids = next(ids for ids in self.model.quality.ordered
                   if len(ids) == 5 and np.isfinite(self.model.quality.reports[ids]).tolist()
                   == [False, False, True, False, True])
        x = self.free[:2].copy()
        x[:, ids] = [[1200, 1100, 1250, 1500, 1300], [1400, 1600, 1300, 1000, 1200]]
        actual = order_quality(x, self.model.quality)
        np.testing.assert_array_equal(actual[:, ids],
                                      [[1150, 1150, 1250, 1300, 1300], [1250] * 5])

    def test_cheaper_tie_wins(self):
        np.testing.assert_array_equal(compute_pareto_mask([2, 1, 3], [10, 10, 11]),
                                      [False, True, True])
        fable = self.df[self.df.Model == "Claude Fable 5.2"]
        high, xhigh = [fable.index[fable.Effort == level][0] for level in ("high", "xhigh")]
        self.assertTrue((self.free[:, high] > self.free[:, xhigh]).any())
        self.assertTrue((self.draws[:, high] == self.draws[:, xhigh]).any())
        self.assertTrue((self.draws[:, high] < self.draws[:, xhigh]).any())

    def test_rank_accounting_and_dominance(self):
        cohort = np.flatnonzero(api.compute_cohort_mask(self.df, 1192.2))
        scores = self.draws[:50, cohort]
        costs = self.costs[:50, cohort]
        fit = api.evaluate_mi_frontier(scores, costs, np.geomspace(0.25, 16, 10))
        np.testing.assert_allclose(fit.mi_expected + fit.mi_sae, scores.mean(axis=0))
        c1, c2 = costs[:, :, None], costs[:, None, :]
        s1, s2 = scores[:, :, None], scores[:, None, :]
        dominated = ((c1 < c2) & (s1 >= s2)) | ((c1 <= c2) & (s1 > s2))
        tied = ((c1 < c2) & (s1 == s2)).any(axis=1)
        np.testing.assert_allclose(fit.p_cheaper_tie, tied.mean(axis=0))
        np.testing.assert_allclose(fit.p_pareto, (~dominated.any(axis=1)).mean(axis=0))

    def test_holdout_ignores_hidden_score(self):
        cv = api.run_imputation_loocv(self.raw)
        altered = self.raw.copy()
        row = cv.iloc[0]
        mask = (altered.Model == row.Model) & (altered.Effort == row.Effort)
        altered.loc[mask, "Arena Score"] += 20
        altered.loc[mask, "Arena_SE"] += 10
        changed = api.run_imputation_loocv(altered).iloc[0]
        for label in ["Point", "Ordered", "Unconstrained"]:
            self.assertEqual(row[label], changed[label])


if __name__ == "__main__":
    unittest.main()
