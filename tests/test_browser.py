"""Offline browser smoke test. Enable with TOKENOMICS_BROWSER=chromium or msedge."""

import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from tokenomics.config import ROOT
from tokenomics.dashboard import write_dashboard
from tokenomics.ranking import load_dataset, rank_settings
from tokenomics.subscriptions import SUBSIDY_PATH, analyze_plans

CHANNEL = os.environ.get("TOKENOMICS_BROWSER")


@unittest.skipUnless(CHANNEL, "Set TOKENOMICS_BROWSER to run Playwright")
class BrowserTests(unittest.TestCase):
    def test_literal_labels_are_searchable(self):
        from playwright.sync_api import sync_playwright

        data, refs = load_dataset()
        ranked, fit = rank_settings(data)
        plans = analyze_plans(ranked, pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers"))
        label = "O'Reilly & <strong>Co</strong>"
        index = ranked.index[~ranked["AA ID"].isin(plans.expanded["AA ID"])][0]
        ranked.loc[index, ["Model", "Provider", "Effort"]] = [label, "Smith & Jones", "it's-fast"]
        with TemporaryDirectory() as tmp, sync_playwright() as playwright:
            path = Path(tmp) / "index.html"
            write_dashboard(path, ranked, fit, refs, plans)
            browser = playwright.chromium.launch(channel=None if CHANNEL == "chromium" else CHANNEL)
            page = browser.new_page()
            page.route(
                "https://cdn.plot.ly/**",
                lambda route: route.fulfill(content_type="application/javascript", body=""),
            )
            page.goto(path.as_uri())
            for query in ["O'Reilly", "Smith & Jones", "it's-fast", "<strong>Co</strong>"]:
                page.locator("#searchBox").fill(query)
                self.assertEqual(page.locator("#tableBody tr").count(), 1)
                self.assertEqual(page.locator("#tableBody a").text_content(), label)
                self.assertEqual(page.locator("#phoneList .entry-model").text_content(), label)
                self.assertEqual(page.locator("#tableBody strong, #phoneList strong").count(), 0)
            browser.close()

    def test_delayed_chart_uses_current_selection(self):
        from playwright.sync_api import sync_playwright

        # Record the real chart renderer's inputs without fetching the CDN in CI.
        recorder = """
        window.Plotly = {
          react(id, traces, layout) { window.plot = {traces, layout}; },
          purge(id) { window.plot = null; }
        };
        """
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel=None if CHANNEL == "chromium" else CHANNEL)
            page = browser.new_page()
            page.set_default_timeout(5000)
            pending = []
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.route("https://cdn.plot.ly/**", lambda route: pending.append(route))
            page.goto((ROOT / "docs/index.html").as_uri(), wait_until="domcontentloaded")
            market = json.loads(page.locator("#market-data").text_content())
            page.locator('[data-mode="sub20"]').click()
            expected = sum(r["plan"] and not r["extra"] for r in market["records"])
            self.assertEqual(page.locator("#tableBody tr").count(), expected)
            pending[0].fulfill(content_type="application/javascript", body=recorder)
            page.wait_for_function("() => !!window.plot")
            chart = page.evaluate("window.plot")
            self.assertEqual(chart["layout"]["xaxis"]["type"], "log")
            self.assertEqual(chart["layout"]["yaxis"]["range"], [market["yMin"], market["yMax"]])
            self.assertEqual(chart["layout"]["shapes"], [])
            self.assertEqual(chart["traces"][1]["line"]["shape"], "hv")
            self.assertEqual(sum(len(t["x"]) for t in chart["traces"][2:]), expected)
            page.locator('[data-mode="api"]').click()
            chart = page.evaluate("window.plot")
            band = chart["layout"]["shapes"][0]
            self.assertEqual((band["x0"], band["x1"]), (market["low"], market["high"]))
            self.assertEqual(sum(len(t["x"]) for t in chart["traces"][2:]), len(market["records"]))
            page.locator("#scoreSource").select_option("arena")
            arena = market["arena"]
            self.assertEqual(page.locator("#tableBody tr").count(), len(arena["records"]))
            self.assertIn("Interpolated", page.locator("#tableBody").inner_text())
            self.assertEqual(page.evaluate("window.plot.layout.yaxis.range"), [arena["yMin"], arena["yMax"]])
            page.locator("#costBasis").select_option("hour")
            hourly = page.evaluate("window.plot")
            self.assertEqual(page.locator("#tableBody tr").count(), 35)
            page.locator("#searchBox").fill("Sol high")
            page.locator("#hours").fill("120")
            self.assertIn("$519.35/mo", page.locator("#tableBody").inner_text())
            self.assertIn("per hour", hourly["layout"]["xaxis"]["title"])
            self.assertEqual(hourly["layout"]["shapes"][0]["x1"], 100)
            self.assertEqual(page.locator("#budgetCap").get_attribute("max"), "10000")
            self.assertIn("Above expected", page.locator("th[data-sort=sae]").inner_text())
            page.locator("#searchBox").fill("Astra medium")
            self.assertIn("-13.24", page.locator("#tableBody").inner_text())
            page.locator("#searchBox").fill("")
            for box in page.locator(".prov-chk:visible").all():
                box.uncheck()
            self.assertIsNone(page.evaluate("window.plot"))
            page.locator("#resetBtn").click()
            self.assertEqual(page.evaluate("window.plot"), chart)
            self.assertEqual(errors, [])
            browser.close()

    def test_explorer(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel=None if CHANNEL == "chromium" else CHANNEL)
            page = browser.new_page(reduced_motion="reduce", viewport={"width": 1366, "height": 850})
            page.set_default_timeout(4000)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            # Exercise the documented offline path without a CDN dependency.
            page.route(
                "https://cdn.plot.ly/**",
                lambda route: route.fulfill(content_type="application/javascript", body=""),
            )
            page.goto((ROOT / "docs/index.html").as_uri())
            find = page.locator
            records = json.loads(find("#market-data").text_content())["records"]
            self.assertIn("Tokenomics", page.title())
            self.assertIn("Chart unavailable", find("#chart").inner_text())
            self.assertEqual(find("#tableBody tr").count(), len(records))
            self.assertIn(records[0]["model"], find("#kpiTopModel").inner_text())
            self.check_view(page, "desktop")
            self.assertEqual(find("[data-cap]").count(), 0)
            find("#scoreSource").select_option("arena")
            find("#searchBox").fill("Astra medium")
            self.assertIn("$7.85", find("#tableBody").inner_text())
            self.assertIn("25.5 h", find("#tableBody").inner_text())
            find("#fitsOnly").check()
            self.assertIn("No matching", find("#tableBody").inner_text())
            find("#hours").fill("8")
            self.assertIn("$7.85", find("#tableBody").inner_text())
            find("#units").select_option("tokens")
            self.assertIn("47,489 tok", find("#tableBody").inner_text())
            find("#resetBtn").click()
            self.assertEqual(find("#units").input_value(), "usd")
            find("#budgetCap").press("End")
            self.assertEqual(
                find("#budgetAmount").inner_text(),
                f"${float(find('#budgetCap').get_attribute('max')) / 100:.2f}",
            )
            find('[data-mode="sub20"]').click()
            self.assertIn("Fable", find("#tierNote").inner_text())
            count = sum(r["plan"] and not r["extra"] for r in records)
            self.assertEqual(find("#tableBody tr").count(), count)
            find("#extraPlans").check()
            self.assertEqual(find("#tableBody tr").count(), sum(r["plan"] for r in records))
            find("#subControls summary").click()
            slider = find("#subControls input").first
            original = slider.input_value()
            slider.press("End" if original == "1" else "Home")
            self.assertNotEqual(slider.input_value(), original)
            find("#resetBtn").click()
            self.assertEqual(slider.input_value(), original)
            self.assertFalse(find("#extraPlans").is_checked())
            find("#subControls summary").click()
            for check in find(".prov-chk:visible").all():
                check.uncheck()
            self.assertIn("No providers", find("#chart").inner_text())
            find("#resetBtn").click()
            page.set_viewport_size({"width": 390, "height": 844})
            find('[data-mode="sub100"]').click()
            page.evaluate("window.scrollTo(0,0)")
            find("#scoreSource").select_option("arena")
            self.assertIn("Extrapolated", find("#phoneList").inner_text())
            find("#costBasis").select_option("hour")
            self.assertIn("/hour", find("#phoneList").inner_text())
            self.check_view(page, "mobile")
            find("#searchBox").fill("absent-model-xyz")
            self.assertIn("No matching", find("#phoneList").inner_text())
            find("#searchBox").fill("")
            find("#phoneList summary").first.click()
            self.assertTrue(find("#phoneList dl").first.is_visible())
            self.assertEqual(errors, [])
            browser.close()

    def check_view(self, page, name):
        self.assertTrue(page.locator("h1").is_visible())
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        if folder := os.environ.get("TOKENOMICS_SCREENSHOTS"):
            page.screenshot(animations="disabled", path=Path(folder) / f"{name}.png")
