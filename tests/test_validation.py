"""Guard the eligibility boundary and identical efficient settings."""

import unittest

import numpy as np
import pandas as pd

from tokenomics.dashboard import market_data
from tokenomics.ranking import best_value_ranges, load_dataset, rank_settings
from tokenomics.snapshot import PERCENTAGES, load_snapshot, validate
from tokenomics.subscriptions import PLAN_IDS, SUBSIDY_PATH, analyze_plans, plan_pool, validate_rules


class SubscriptionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.api, cls.fit = rank_settings(load_dataset()[0])
        cls.settings = pd.read_csv(PLAN_IDS)
        cls.rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")

    def test_missing_id_in_rolling_snapshot(self):
        key = self.settings["AA ID"].iloc[0]
        for extra in [True, False]:
            with self.assertRaisesRegex(ValueError, key):
                plan_pool(self.api[self.api["AA ID"] != key], self.rules, include_extra=extra)

    def test_duplicate_id_or_wrong_label(self):
        for settings in [
            pd.concat([self.settings, self.settings.iloc[:1]]),
            self.settings.assign(Effort="wrong"),
            self.settings.assign(Model="wrong"),
            self.settings.drop(columns="Effort"),
        ]:
            with self.assertRaises(ValueError):
                plan_pool(self.api, self.rules, settings=settings)

    def test_no_api_only_subsidy_or_unreviewed_provider_change(self):
        with self.assertRaisesRegex(ValueError, "API-only"):
            plan_pool(self.api, self.rules.assign(Sub_Mult_20=2))
        with self.assertRaisesRegex(ValueError, "Provider mismatch"):
            plan_pool(self.api, self.rules.assign(Provider=self.rules.Provider.replace("Muse", "Renamed")))

    def test_invalid_multiplier(self):
        for v in [0, -1, np.nan, np.inf, "invalid"]:
            with self.subTest(v=v), self.assertRaisesRegex(ValueError, "Sub_Mult_100"):
                validate_rules(self.rules.assign(Sub_Mult_100=v))

    def test_ambiguous_or_incomplete_rules(self):
        for rules in [
            pd.concat([self.rules, self.rules.iloc[:1]]),
            self.rules.drop(columns="Sub_Mult_20"),
            self.rules.assign(Model_Prefix=""),
            self.rules.assign(Model_Prefix=[f"unknown{i}" for i in range(len(self.rules))]),
        ]:
            with self.assertRaises(ValueError):
                plan_pool(self.api, rules)

    def test_dashboard_rejects_unrepresentable_prices(self):
        for v in [0.9, 80.1, 2.35]:
            with self.assertRaisesRegex(ValueError, "Slider"):
                market_data(
                    self.api,
                    self.fit,
                    analyze_plans(
                        self.api,
                        self.rules.assign(
                            Sub_Mult_20=self.rules.Sub_Mult_20.where(
                                self.rules.Model_Prefix == "Claude Fable", v
                            )
                        ),
                    ),
                )


class SnapshotSchemaTests(unittest.TestCase):
    def test_percentage_bounds_and_native_units(self):
        frame = load_snapshot()
        for column in PERCENTAGES:
            for value in [-0.1, 100.1, 9999]:
                bad = frame.copy()
                bad.loc[0, column] = value
                with (
                    self.subTest(column=column, value=value),
                    self.assertRaisesRegex(ValueError, "percentage"),
                ):
                    validate(bad)
        validate(frame.assign(**{"AA-Briefcase": 1500, "AA-Omniscience": 120}))

    def test_dates_are_iso_calendar_days(self):
        for column in ["Snapshot", "Released"]:
            for value in ["12/02/2026", "2026-12-2", "2026-12-02T00:00", "2026-11-31"]:
                with self.subTest(column=column, value=value), self.assertRaises(ValueError):
                    validate(load_snapshot().assign(**{column: value}))

    def test_missing_metadata_names_the_column(self):
        with self.assertRaisesRegex(ValueError, "Provider"):
            validate(load_snapshot().drop(columns="Provider"))


class SensitivityTests(unittest.TestCase):
    def test_zero_penalty_winners(self):
        df = pd.DataFrame(
            dict(Model=list("ABCD"), Effort=["high"] * 4, Cost=[1, 1, 2, 3], Score=[100, 100, 100, 99])
        )
        api, line = rank_settings(df)
        plan, _ = rank_settings(api.assign(Sub_Cost=api.Cost), api_slope=line.slope)
        for rows, sub in [(api, False), (plan, True)]:
            table = best_value_ranges(rows, subscription=sub).set_index("Model")
            self.assertEqual(set(table.index), set("ABC"))
            self.assertEqual(table.loc["C", ["From", "To"]].tolist(), [0, 0])

    def test_boundary_only_and_narrow_winners(self):
        for delta in (0.0, 1e-10):
            df = pd.DataFrame(
                dict(Model=["A", "B", "C"], Effort=["x"] * 3, Score=[10, 20 + delta, 30], Cost=[1, 2, 4])
            )
            rows = best_value_ranges(rank_settings(df)[0]).set_index("Model")
            self.assertAlmostEqual(rows.loc["B", "To"] - rows.loc["B", "From"], 2 * delta, places=12)

    def test_identical_settings_share_switching_interval(self):
        frame = pd.DataFrame(
            dict(
                Model=["A", "B", "C", "D"], Effort=["high"] * 4, Cost=[1, 1, 2, 1], Score=[100, 100, 120, 90]
            )
        )
        ranked, _ = rank_settings(frame)
        ranges = best_value_ranges(ranked).set_index("Model")
        self.assertEqual(set(ranges.index), {"A", "B", "C"})
        for model in ("A", "B"):
            self.assertEqual(ranges.loc[model, "From"], 20)
            self.assertEqual(ranges.loc[model, "To"], np.inf)
        self.assertEqual(ranges.loc["C", "To"], 20)
