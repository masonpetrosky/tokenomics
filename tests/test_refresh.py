"""Regression checks at the boundaries between import, ranking and publication."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from tokenomics.charts import save_tier_comparison_chart
from tokenomics.config import DEFAULT_TIER
from tokenomics.dashboard import market_data, write_dashboard
from tokenomics.diagnostics import reconciliation
from tokenomics.frontier import compute_pareto_mask, fit_budget_frontier
from tokenomics.ranking import load_dataset, rank_settings
from tokenomics.sensitivity import sensitivity
from tokenomics.snapshot import load_snapshot, save_snapshot
from tokenomics.subscriptions import SUBSIDY_PATH, analyze_plans, fit_tier, parent_scenarios, plan_pool
from tokenomics.summaries import plan_sections
from tokenomics.tables import render_reports, replace_sections


class RefreshTests(unittest.TestCase):
    def test_absent_optional_matches_and_translated_elo(self):
        snapshot = load_snapshot()
        snapshot["AA-Briefcase"] -= 2500
        ranked, fit = rank_settings(load_dataset(snapshot)[0])
        refs = load_dataset(snapshot)[1]
        stability = sensitivity(snapshot, ranked)
        self.assertNotIn("Legacy Elo ratio", stability.scenarios.Scenario.tolist())
        plans = analyze_plans(ranked, pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            originals = SUBSIDY_PATH.parent
            for file in ["aa_coding_agents.csv", "agent_arena.csv"]:
                rows = pd.read_csv(originals / file)
                rows["Model"] = "Expired " + rows.Model
                rows.to_csv(root / "data" / file, index=False)
            with (
                patch("tokenomics.arena.ROOT", root),
                patch("tokenomics.usage.ROOT", root),
                patch("tokenomics.diagnostics.DATA_DIR", root / "data"),
            ):
                market, _ = market_data(ranked, fit, plans)
                for key in ("arena", "measured", "hourly"):
                    self.assertIsNone(market[key])
                write_dashboard(root / "index.html", ranked, fit, refs, plans, stability)
                self.assertNotIn("Legacy Elo ratio", (root / "index.html").read_text("utf8"))
                joins = reconciliation(ranked)
                self.assertEqual(set(joins.Status), {"Unused", "Uncovered"})
                rows.loc[0, "Model"] = ranked.Model.iloc[0]
                rows.loc[0, "Effort"] = "renamed"
                rows.to_csv(root / "data" / file, index=False)
                self.assertIn("Check effort or missing run", reconciliation(ranked).Review.tolist())

    def test_parent_scenarios_and_tied_plan_summary(self):
        ranked, fit = rank_settings(load_dataset()[0])
        plans = analyze_plans(ranked, pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers"))
        cases = parent_scenarios(plans)
        defaults = cases[cases.Scale == 3]
        self.assertEqual(set(defaults.Parent), {"GPT-6.2 Astra"})
        np.testing.assert_allclose(defaults["Astra multiplier"], [22.5, 52.8, 53.1])
        self.assertEqual(defaults["Default assumption"].str.contains("Sol").tolist(), [True, False, False])
        tied = plans.tiers[100][0].head(2).copy()
        tied["Sub_Rank"] = 1
        tied["Sub_Value"] = 100.0
        summary = plan_sections({100: tied}, fit, 0)["summary"]
        self.assertIn("— | — | 100.00 | Tie", summary)
        self.assertNotIn(f"${tied.Sub_Cost.iloc[0]:.4f}", summary)

    def test_csv_round_trip_and_preservation(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "snapshot.csv"
            snapshot = load_snapshot().iloc[::-1]
            save_snapshot(snapshot, target)
            pd.testing.assert_frame_equal(load_snapshot(target), snapshot.reset_index(drop=True))
            original = target.read_bytes()
            for invalid in ("", "   ", "NA"):
                with self.subTest(provider=invalid), self.assertRaises(ValueError):
                    save_snapshot(snapshot.assign(Provider=invalid), target)
                self.assertEqual(target.read_bytes(), original)
            with (
                patch.object(Path, "replace", side_effect=PermissionError),
                self.assertRaises(PermissionError),
            ):
                save_snapshot(snapshot, target)
            self.assertEqual(target.read_bytes(), original)
            self.assertEqual(list(Path(folder).iterdir()), [target])

    def test_unknown_provider_is_visible_in_plans(self):
        snapshot = load_snapshot()
        snapshot.loc[snapshot.Provider == "Google", "Provider"] = "New provider"
        ranked, fit = rank_settings(load_dataset(snapshot)[0])
        rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
        rules["Provider"] = rules.Provider.replace("Google", "New provider")
        market, _ = market_data(ranked, fit, analyze_plans(ranked, rules))
        self.assertTrue(market["otherPlans"])
        tier, _ = fit_tier(plan_pool(ranked, rules), rules, DEFAULT_TIER)
        with tempfile.TemporaryDirectory() as tmp:
            chart = Path(tmp) / "tier.png"
            save_tier_comparison_chart({f"${DEFAULT_TIER}/mo": tier}, chart)
            self.assertTrue(chart.is_file())

    def test_malformed_regions_stop_publication(self):
        section = "<!-- generated:a -->\nold\n<!-- end:a -->"
        for invalid in ("", section + section, section[:-3]):
            with self.assertRaises(ValueError):
                replace_sections(invalid, {"a": "new"})
        malformed = "<!-- generated:a -->\n| 1 | old |\n| **2** | stale |\n| 3 | old |\n<!-- end:a -->"
        self.assertEqual(replace_sections(malformed, {"a": "new"}), section.replace("old", "new"))

    def test_changed_cohort_refreshes_all_counts(self):
        rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
        full = load_snapshot()
        approved = plan_pool(rank_settings(load_dataset(full)[0])[0], rules)
        subset = full[full["AA ID"].isin(approved["AA ID"])]
        data, refs = load_dataset(subset)
        ranked, fit = rank_settings(data)
        reports = render_reports(ranked, fit, refs, analyze_plans(ranked, rules), sensitivity(subset, ranked))
        overview = next(text for path, text in reports.items() if path.name == "README.md")
        self.assertIn(f"covers {len(subset)} settings", overview)
        self.assertNotIn(f"All {len(full)} settings", overview)
        self.assertEqual(
            overview.split("<!-- generated:api-ranking -->")[1].split("<!-- end:")[0].count("\n| "),
            min(10, len(subset)) + 2,
        )

    def test_manifest_history(self):
        from tokenomics.snapshot import snapshot_digest

        frame = load_snapshot()
        with tempfile.TemporaryDirectory() as tmp:
            csv = Path(tmp) / "test.csv"
            save_snapshot(frame, csv, manifest={"feed": "first"})
            digest = snapshot_digest(csv)
            csv.write_bytes(csv.read_bytes().replace(b"\n", b"\r\n"))
            self.assertEqual(snapshot_digest(csv), digest)
            save_snapshot(frame, csv, manifest={"feed": "second"})
            folder = csv.parent / "imports" / digest
            records = {p.name: p.read_bytes() for p in folder.glob("*.json")}
            self.assertEqual(len(records), 2)
            original = Path.replace

            def blocked(path, target):
                if target == csv:
                    raise PermissionError
                return original(path, target)

            with patch.object(Path, "replace", blocked), self.assertRaises(PermissionError):
                save_snapshot(frame, csv, manifest={"feed": "third"})
            self.assertEqual(records, {p.name: p.read_bytes() for p in folder.glob("*.json")})

    def test_matrix_source_keys(self):
        from tokenomics.arena import score_arena
        from tokenomics.snapshot import validate

        data = load_dataset()[0]
        arena = pd.read_csv(SUBSIDY_PATH.parent / "agent_arena.csv")
        for bad in [
            arena.assign(Model=" "),
            arena.assign(Effort="high "),
            arena.assign(Snapshot="12/28/2026"),
        ]:
            with self.assertRaises(ValueError):
                score_arena(data, bad)
        for col in ["Provider", "Profile"]:
            frame = load_snapshot()
            idx = frame.index[frame.Model.duplicated()][0]
            frame.loc[idx, col] += "-other"
            with self.assertRaisesRegex(ValueError, "Conflicting"):
                validate(frame)

    def test_market_contract(self):
        data, _ = load_dataset()
        with self.assertRaisesRegex(ValueError, "Sub_Cost"):
            rank_settings(data, api_slope=1)
        with self.assertRaisesRegex(ValueError, "slope"):
            rank_settings(data.assign(Sub_Cost=data.Cost), api_slope=np.inf)
        for invalid in [np.nan, 0, -1, np.inf]:
            with self.assertRaises(ValueError):
                rank_settings(data.assign(Sub_Cost=invalid), api_slope=1)

    def test_random_markets_against_pairwise_dominance(self):
        rng = np.random.default_rng(4321)
        for size in range(1, 70):
            # Discrete prices and qualities deliberately generate exact ties.
            costs = rng.integers(1, 20, size) / 5
            scores = rng.integers(1, 10, size)
            expected = [
                not np.any(((costs < c) & (scores >= q)) | ((costs <= c) & (scores > q)))
                for c, q in zip(costs, scores, strict=True)
            ]
            np.testing.assert_array_equal(compute_pareto_mask(costs, scores), expected)
            fit, share = fit_budget_frontier(costs, scores)
            self.assertAlmostEqual(share.sum(), 1)
            self.assertGreaterEqual(fit.slope, -1e-12)
            self.assertTrue((share[~np.array(expected)] == 0).all())
