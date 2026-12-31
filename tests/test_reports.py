"""Rebuild without touching the working tree and check the committed reports."""

import contextlib
import io
import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd
from openpyxl import load_workbook
from PIL import Image, ImageChops, ImageStat

from run_all import RollbackError, build, publish, staging_directory
from tokenomics.config import ROOT, TIERS
from tokenomics.subscriptions import PLAN_IDS, fit_tier
from tokenomics.tables import updated_reports
from tokenomics.workbooks import write_formatted_workbook


def split_dashboard(folder: Path):
    html = (folder / "docs/index.html").read_text("utf8")
    match = re.search(r'<script id="market-data" type="application/json">(.*?)</script>', html)
    if not match:
        raise AssertionError("Missing embedded market data")
    data = json.loads(match[1])
    return html[: match.start(1)] + html[match.end(1) :], data


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.folder = Path(tmp.name)
        with (
            contextlib.redirect_stdout(io.StringIO()),
            patch("pandas.read_csv", wraps=pd.read_csv) as reads,
            patch("tokenomics.subscriptions.fit_tier", wraps=fit_tier) as fits,
        ):
            build(output_root=cls.folder)
        cls.plan_reads = sum(call.args[0] == PLAN_IDS for call in reads.call_args_list)
        cls.fitted_tiers = [call.args[2] for call in fits.call_args_list]

    def test_added_agent_and_modified_pricing(self):
        from tokenomics import usage
        from tokenomics.ranking import load_dataset
        from tokenomics.subscriptions import SUBSIDY_PATH

        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = folder / "data"
            data.mkdir()
            agents = pd.read_csv(ROOT / "data/aa_coding_agents.csv")
            tasks, _ = load_dataset()
            uncovered = tasks.merge(agents, on=["Model", "Effort"], how="left", indicator=True)
            new = uncovered[uncovered._merge == "left_only"].iloc[0]
            additional = agents.iloc[:1].assign(
                Model=new.Model, Effort=new.Effort, **{"Agent ID": "synthetic-extra"}
            )
            pd.concat([agents, additional]).to_csv(data / "aa_coding_agents.csv", index=False)
            rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
            rules.loc[rules.Model_Prefix == "Claude Opus", "Sub_Mult_100"] = 59.4
            rules.to_excel(folder / "test.xlsx", index=False, sheet_name="Subsidy Multipliers")
            from shutil import copyfile

            from tokenomics import diagnostics

            copyfile(ROOT / "data/agent_arena.csv", data / "agent_arena.csv")
            with (
                patch.object(usage, "ROOT", folder),
                patch.object(diagnostics, "DATA_DIR", data),
                patch("run_all.SUBSIDY_PATH", folder / "test.xlsx"),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                build(output_root=folder)
            market = split_dashboard(folder)[1]
            baseline = split_dashboard(self.folder)[1]
            self.assertEqual(
                sum(bool(r["usage"]) for r in market["records"]),
                sum(bool(r["usage"]) for r in baseline["records"]) + 1,
            )
            self.assertEqual([r["id"] for r in market["records"]], [r["id"] for r in baseline["records"]])
            self.assertIn(59.4, market["tiers"]["sub100"].values())
            self.assertIn("59.4×", (folder / "SUBSCRIPTIONS.md").read_text("utf8"))
            book = pd.read_excel(folder / "outputs/subscription_model_ranking.xlsx", sheet_name=None)
            self.assertIn(59.4, book["Ranking"]["Subsidy_Multiplier"].values)
            self.assertIn("GPT-6.2 Astra", book["Subsidy Multipliers"].Model_Prefix.values)
            self.assertFalse(book["Ranking"]["Allowance source"].isna().any())
            self.assertEqual(len(list((folder / "outputs").iterdir())), 5)

    def test_one_plan_analysis_per_build(self):
        self.assertEqual(self.plan_reads, 1)
        self.assertEqual(self.fitted_tiers, list(TIERS))

    def test_workbooks(self):
        books = list((self.folder / "outputs").glob("*.xlsx"))
        self.assertEqual(len(books), 2)
        for path in books:
            current = pd.read_excel(ROOT / "outputs" / path.name, sheet_name=None)
            generated = pd.read_excel(path, sheet_name=None)
            self.assertEqual(list(current), list(generated))
            for sheet, frame in generated.items():
                with self.subTest(book=path.name, sheet=sheet):
                    pd.testing.assert_frame_equal(current[sheet], frame, rtol=1e-10, atol=1e-10)

    def test_dashboard(self):
        html, market = split_dashboard(self.folder)
        published, expected = split_dashboard(ROOT)
        self.assertNotIn("@@", html)
        self.assertEqual(html, published)
        for actual, target in [
            (market, expected),
            (market["arena"], expected["arena"]),
            (market["measured"], expected["measured"]),
        ]:
            if actual is None or target is None:
                self.assertIs(actual, target)
                continue
            # Hourly and per-task fits both vary slightly across math libraries.
            for fit, reference in [(actual, target), (actual["hourly"], target["hourly"])]:
                if fit is None or reference is None:
                    self.assertIs(fit, reference)
                    continue
                for key in ("slope", "intercept"):
                    self.assertAlmostEqual(fit.pop(key), reference.pop(key), places=10)
            pd.testing.assert_frame_equal(
                pd.DataFrame(actual.pop("records")),
                pd.DataFrame(target.pop("records")),
                rtol=1e-10,
                atol=1e-10,
            )
        self.assertEqual(market, expected)

    def test_charts(self):
        charts = list((self.folder / "outputs").glob("*.png"))
        self.assertEqual(len(charts), 3)
        for chart in charts:
            for path in [chart, ROOT / "outputs" / chart.name]:
                with Image.open(path) as image:
                    self.assertEqual(image.format, "PNG")
                    image.verify()
            # Compare downsampled color and layout while tolerating font rasterization differences.
            with Image.open(chart) as actual, Image.open(ROOT / "outputs" / chart.name) as expected:
                self.assertAlmostEqual(
                    actual.width / actual.height, expected.width / expected.height, delta=0.02
                )
                diff = ImageChops.difference(
                    actual.convert("RGB").resize((160, 100)), expected.convert("RGB").resize((160, 100))
                )
                self.assertLess(max(ImageStat.Stat(diff).mean), 3.0, chart.name)

    def test_published_tables(self):
        for path, updated in updated_reports().items():
            self.assertEqual((self.folder / path.name).read_text("utf8"), updated)
            self.assertEqual(
                path.read_text("utf8"), updated, f"Refresh {path.name} with python -m tokenomics.tables"
            )


class WorkbookTests(unittest.TestCase):
    def test_external_labels_round_trip_as_text(self):
        labels = ["=1+1", "#N/A", "=SUM(A1:A2)", "O'Reilly & Co"]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "labels.xlsx"
            write_formatted_workbook(
                path, {"Inputs": pd.DataFrame({"Model": labels, "Rank": range(len(labels))})}
            )
            book = load_workbook(path)
            self.addCleanup(book.close)
            for i, label in enumerate(labels, start=2):
                cell = book.active.cell(i, 1)
                self.assertEqual((cell.value, cell.data_type), (label, "s"))
                self.assertEqual(book.active.cell(i, 2).data_type, "n")


class PublicationTests(unittest.TestCase):
    def test_failed_restore_preserves_backup_and_continues(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "outputs").mkdir()
            replace = Path.replace

            def simulate_locks(source, target):
                if source.name == "index.html" or (source.name == "b" and "backup" in source.parts):
                    raise PermissionError("locked")
                return replace(source, target)

            with self.assertRaises(RollbackError) as caught, staging_directory(root) as stage:
                (stage / "outputs").mkdir()
                (stage / "docs").mkdir()
                (stage / "docs/index.html").touch()
                for name in ["a", "b"]:
                    (stage / "outputs" / name).write_text("new")
                    (root / "outputs" / name).write_text("original")
                with patch.object(Path, "replace", simulate_locks):
                    publish(stage, root)
            backup = stage / "backup/outputs/b"
            self.assertIn(str(backup), str(caught.exception))
            self.assertIsInstance(caught.exception.__cause__, PermissionError)
            self.assertEqual(backup.read_text(), "original")
            self.assertEqual((root / "outputs/b").read_text(), "new")
            self.assertEqual((root / "outputs/a").read_text(), "original")

    def test_markdown_failure_restores_reports_and_removes_new_files(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage = root / "stage"
            (stage / "outputs").mkdir(parents=True)
            (stage / "docs").mkdir()
            (stage / "outputs/new.png").write_bytes(b"new")
            (root / "README.md").write_text("original")
            (stage / "README.md").write_text("updated")
            locked = stage / "SUBSCRIPTIONS.md"
            locked.touch()
            replace = Path.replace

            def simulate_lock(path, target):
                if path == locked:
                    raise PermissionError("file in use")
                return replace(path, target)

            with patch.object(Path, "replace", simulate_lock), self.assertRaises(PermissionError):
                publish(stage, root)
            self.assertEqual((root / "README.md").read_text(), "original")
            self.assertFalse((root / "outputs/new.png").exists())

    def test_rollback_after_failed_replacement(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage = root / "stage"
            for folder in (root, stage):
                (folder / "outputs").mkdir(parents=True)
                (folder / "docs").mkdir()
            report = root / "outputs" / "report"
            report.write_text("original")
            (stage / "outputs" / "report").write_text("updated")
            locked = stage / "docs" / "index.html"
            locked.touch()
            replace = Path.replace

            def simulate_lock(path, target):
                if path == locked:
                    raise PermissionError("file in use")
                return replace(path, target)

            with patch.object(Path, "replace", simulate_lock), self.assertRaises(PermissionError):
                publish(stage, root)
            self.assertEqual(report.read_text(), "original")
            self.assertFalse((root / "docs" / "index.html").exists())
