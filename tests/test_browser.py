"""Offline browser smoke test. Enable with TOKENOMICS_BROWSER=chromium or msedge."""

import json
import math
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
            self.assertEqual(
                page.locator("#tableBody tr").count(), sum(bool(r["usage"]) for r in arena["records"])
            )
            row = next(r for r in arena["records"] if r["usage"] and r["hourCost"] >= 1)
            page.locator("#searchBox").fill(row["model"] + " " + row["effort"])
            page.locator("#hours").fill("120")
            price = row["usage"]["taskUSD"] * 3600 / row["usage"]["seconds"]
            self.assertIn(f"${price * 120:,.2f}/mo", page.locator("#tableBody").inner_text())
            self.assertIn("per hour", hourly["layout"]["xaxis"]["title"])
            self.assertEqual(hourly["layout"]["shapes"][0]["x1"], 100)
            self.assertEqual(page.locator("#budgetCap").get_attribute("max"), "10000")
            self.assertIn("Above expected", page.locator("th[data-sort=sae]").inner_text())
            self.assertGreater(price, 0)

            expected = arena["hourly"]["intercept"] + arena["hourly"]["slope"] * math.log2(row["hourCost"])
            self.assertIn(f"{row['score'] - expected:+.2f}", page.locator("#tableBody").inner_text())
            page.locator("#searchBox").fill("")
            for box in page.locator(".prov-chk:visible").all():
                box.uncheck()
            self.assertIsNone(page.evaluate("window.plot"))
            page.locator("#resetBtn").click()
            self.assertEqual(page.evaluate("window.plot"), chart)
            self.assertEqual(errors, [])
            browser.close()

    def test_chart_budget_and_scenario(self):
        from playwright.sync_api import sync_playwright
        from plotly.offline import get_plotlyjs

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel=None if CHANNEL == "chromium" else CHANNEL)
            page = browser.new_page(viewport={"width": 1366, "height": 850})
            page.set_default_timeout(8000)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            bundle = get_plotlyjs()
            self.assertIn("plotly.js v2.35.2", bundle[:100])
            page.route(
                "https://cdn.plot.ly/**",
                lambda route: route.fulfill(body=bundle, content_type="application/javascript"),
            )
            page.goto((ROOT / "docs/index.html").as_uri())
            find = page.locator
            find("#chart .point").first.wait_for()
            self.assertIn("per task", find("#chart .xtitle").text_content())
            records = json.loads(find("#market-data").text_content())["records"]
            self.assertEqual(find("#chart .point").count(), len(records))
            fit = find("#fitExplanation").inner_text()
            prices = [r[key] for r in records for key in ["api_cost", "hourCost"] if key in r]
            cutoffs = page.evaluate("ps => ps.map(p=>Number(minimumBudget(p,6)))", prices)
            for price, cutoff in zip(prices, cutoffs, strict=True):
                self.assertGreaterEqual(cutoff, price)
                self.assertLess(cutoff - 0.000001, price)
            for cents in [0.0005, 0.07, 1.10, 1.102296, 1.11]:
                cutoff = float(page.evaluate("p=>centBudget(p)", cents))
                self.assertGreaterEqual(cutoff, cents)
                self.assertLess(cutoff - 0.01, cents)
            for amount in ["0.05", "0.07", "0.08", "1.10", "1.103", "1.11"]:
                find("#budgetDollars").fill(amount)
                options = [r for r in records if r["api_cost"] <= float(amount)]
                if options:
                    winner = max(options, key=lambda r: (r["score"], -r["api_cost"]))
                    actual = find("#budgetResult").inner_text().lower()
                    self.assertIn(winner["model"].lower(), actual)
                    self.assertIn(winner["effort"], actual)
                else:
                    self.assertIn("No selected", find("#budgetResult").inner_text())
                self.assertEqual(fit, find("#fitExplanation").inner_text())
            find("#scoreSource").select_option("arena")
            find("#budgetDollars").fill("29")
            self.assertIn("Fable", find("#budgetResult").inner_text())
            find("#costBasis").select_option("hour")
            find("#productivity summary").click()
            self.assertEqual(find("#agentRanks tr").count(), find("#chart .point").count())
            find("#productivity summary").click()
            find("#transferChecks summary").click()
            self.assertIn("Nearest anchor", find("#transferResults").inner_text())
            self.assertIn("Absolute errors", find("#transferResults").inner_text())
            self.check_view(page, "transfer")
            find("#transferChecks summary").click()
            page.set_viewport_size({"width": 390, "height": 844})
            page.wait_for_function("() => document.querySelector('#chart .main-svg').clientWidth <= 390")
            self.assertIn("per hour", find("#chart .xtitle").text_content())
            self.assertGreater(find("#chart .point").count(), 0)
            find("#chart").scroll_into_view_if_needed()
            self.check_view(page, "real-chart")
            find("#resetBtn").click()
            find('[data-mode="sub100"]').click()
            self.assertIn("3× GPT-6.2 Astra", find("#decisionNote").inner_text())
            key = next(r["family"] for r in records if r["model"] == "GPT-6.3 Astra")
            find("#subControls summary").click()
            find("#sl_" + key).press("ArrowRight")
            self.assertIn("Custom allowance", find("#decisionNote").inner_text())
            find('.prov-chk[value="Google"]').uncheck()
            find("#hours").fill("12")
            find("#searchBox").fill("Muse")
            find("#shareBtn").click()
            url = find("#scenarioUrl").input_value()
            selectors = ["#kpiTopModel", "#scopeCounts", "#tableMeta", "#decisionNote"]
            expected = [find(s).inner_text() for s in selectors]
            page.goto(url)
            self.assertEqual([find(s).inner_text() for s in selectors], expected)
            self.assertFalse(find('.prov-chk[value="Google"]').is_checked())
            self.assertEqual(find("#searchBox").input_value(), "Muse")
            find("#resetBtn").click()
            self.assertIn("3× GPT-6.2 Astra", find("#decisionNote").inner_text())
            self.assertTrue(find('.prov-chk[value="Google"]').is_checked())
            self.assertEqual(errors, [])
            browser.close()

    def test_token_scope_and_reversals(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel=None if CHANNEL == "chromium" else CHANNEL)
            page = browser.new_page()
            page.set_default_timeout(5000)
            page.route(
                "https://cdn.plot.ly/**",
                lambda route: route.fulfill(content_type="application/javascript", body=""),
            )
            page.goto((ROOT / "docs/index.html").as_uri())
            find = page.locator
            m = json.loads(find("#market-data").text_content())
            find("#costBasis").select_option("hour")
            find("#stressPanel summary").click()
            self.assertGreater(find("#stressResults tr").count(), 0)
            if m["usageDate"] == "2026-12-30":
                self.assertIn("rate +10%", find("#stressResults").inner_text())
            self.check_view(page, "rate-trials")
            find("#resetBtn").click()
            find("#scoreSource").select_option("measured")
            find('[data-mode="sub20"]').click()
            find("#units").select_option("tokens")
            find("#hours").fill("1")
            find("#fitsOnly").check()
            timed = [r for r in m["measured"]["records"] if r["usage"] and r["plan"] and not r["extra"]]
            fits = [r for r in timed if r["usage"]["output"] * 3600 / r["usage"]["seconds"] <= 10000000]
            expected = f"{len(timed)} timed · {len(fits)} meet hours"
            self.assertIn(expected, find("#scopeCounts").inner_text())
            if max(fits, key=lambda r: r["score"])["fees"]["sub20"] is None:
                self.assertIn("Separate API", find("#paceResult").inner_text())
            find("#shareBtn").click()
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(find("#scenarioUrl").input_value())
            self.assertIn(expected, find("#scopeCounts").inner_text())
            for field in ["hours", "tokens"]:
                original = find("#" + field).input_value()
                find("#" + field).fill("")
                self.assertIn("filter paused", find("#phoneList").inner_text())
                self.assertIn("filter paused", find("#tableBody").text_content())
                find("#" + field).fill("0")
                self.assertIn("filter paused", find("#phoneList").inner_text())
                find("#" + field).fill(original)
                self.assertIn(expected, find("#scopeCounts").inner_text())
            if any(r["fees"]["sub20"] is None for r in fits):
                self.assertIn("Separate API", find("#phoneList").inner_text())
            find("#scopeCounts").scroll_into_view_if_needed()
            self.check_view(page, "token-scope")
            find("#units").select_option("usd")
            self.assertNotIn("Separate API", find("#phoneList").inner_text())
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
            self.assertEqual(page.url, (ROOT / "docs/index.html").as_uri())
            find("#stability summary").click()
            self.assertEqual(
                find("#stability tbody tr").count(),
                len(pd.read_excel(ROOT / "outputs/aa_score_vs_cost_ranking.xlsx", sheet_name="Scenarios")),
            )
            self.assertIn("Equal weights", find("#stability").inner_text())
            self.check_view(page, "desktop")
            find("#stability summary").click()
            find("#scoreSource").select_option("arena")
            leader = json.loads(find("#market-data").text_content())["arena"]["records"][0]
            self.assertIn(leader["source"], find("#kpiTopSub").inner_text())
            if leader["interval"]:
                self.assertIn(leader["interval"], find("#kpiTopSub").inner_text())
            find("#scoreSource").select_option("measured")
            self.assertTrue(find("#stability").is_hidden())
            self.assertIn("Measured", find("#kpiTopSub").inner_text())
            self.assertNotIn("Extrapolated", find("#tableBody").inner_text())
            self.assertIn("Reported CI", find("#tableBody").inner_text())
            find("#costBasis").select_option("hour")
            self.assertIn("Measured", find("#kpiTopSub").inner_text())
            find("#resetBtn").click()
            self.assertEqual(find("[data-cap]").count(), 0)
            find("#scoreSource").select_option("arena")
            source = json.loads(find("#market-data").text_content())["arena"]
            sample = next(r for r in source["records"] if r["usage"] and r["hourCost"] >= 1)
            find("#searchBox").fill(sample["model"] + " " + sample["effort"])
            rate = sample["usage"]["taskUSD"] * 3600 / sample["usage"]["seconds"]
            self.assertIn(f"${rate:,.2f}", find("#tableBody").inner_text())
            self.assertIn(f"{200 / rate:.1f} h", find("#tableBody").inner_text())
            find("#hours").fill("100000000")
            find("#fitsOnly").check()
            self.assertIn("No matching", find("#tableBody").inner_text())
            find("#hours").fill(str(100 / rate))
            self.assertIn(f"${rate:,.2f}", find("#tableBody").inner_text())
            find("#fitsOnly").uncheck()
            find("#units").select_option("tokens")
            tokens = sample["usage"]["output"] * 3600 / sample["usage"]["seconds"]
            self.assertIn(f"{tokens:,.0f} tok", find("#tableBody").inner_text())
            find("#resetBtn").click()
            self.assertEqual(find("#units").input_value(), "usd")
            summary = find("#kpiTopModel").inner_text()
            efforts = find("#effortTable").text_content()
            find("#fitsOnly").check()
            count = sum(bool(r["usage"]) and r["hourCost"] * 160 <= 200 for r in records)
            self.assertEqual(find("#tableBody tr").count(), count)
            find("#hours").fill("100000000")
            self.assertIn("No matching", find("#tableBody").inner_text())
            self.assertEqual(find("#kpiTopModel").inner_text(), summary)
            self.assertEqual(find("#effortTable").text_content(), efforts)
            find("#resetBtn").click()
            find("#budgetCap").press("End")
            self.assertEqual(
                find("#budgetAmount").inner_text(),
                f"${float(find('#budgetCap').get_attribute('max')) / 100:.2f}",
            )
            find('[data-mode="sub20"]').click()
            self.assertIn("Fable", find("#tierNote").inner_text())
            find("#searchBox").fill("Fable")
            self.assertIn("API only", find("#tableBody").inner_text())
            family = next(r["family"] for r in records if r["model"] == "Claude Fable 5.2")
            excluded = find("#sl_" + family)
            self.assertTrue(excluded.is_disabled())
            for basis in ["hour", "task"]:
                find("#costBasis").select_option(basis)
                before = find("#tableBody").inner_text()
                excluded.evaluate("(el) => {el.value = 80; el.dispatchEvent(new Event('input'))}")
                self.assertEqual(before, find("#tableBody").inner_text())
                self.assertIn("API only", before)
                excluded.evaluate("(el) => {el.value = 1; el.dispatchEvent(new Event('input'))}")
            find("#hours").fill("0.1")
            find("#fitsOnly").check()
            self.assertIn("No matching", find("#tableBody").inner_text())
            find("#fitsOnly").uncheck()
            find("#searchBox").fill("Muse Ember max")
            muse = next(r for r in records if r["model"] == "Muse Ember 1.1" and r["effort"] == "max")
            tiers = json.loads(find("#market-data").text_content())["tiers"]
            high = 15 * tiers["sub20"][muse["family"]] / muse["hourCost"]
            power = 50 * tiers["sub100"][muse["family"]] / muse["hourCost"]
            self.assertIn(f"{high:.1f} h", find("#tableBody").inner_text())
            find("#hours").fill(str((high + power) / 2))
            find("#fitsOnly").check()
            self.assertIn("No matching", find("#tableBody").inner_text())
            find('[data-mode="sub100"]').click()
            self.assertIn(f"{power:.1f} h", find("#tableBody").inner_text())
            self.assertIn("Ties", find("#decisionNote").inner_text())
            self.assertIn("coding tasks", find("#tableBody").inner_text())
            find('[data-mode="sub20"]').click()
            find("#resetBtn").click()
            count = sum(r["plan"] and not r["extra"] for r in records)
            self.assertEqual(find("#tableBody tr").count(), count)
            find("#extraPlans").check()
            self.assertEqual(find("#tableBody tr").count(), sum(r["plan"] for r in records))
            find("#subControls summary").click()
            slider = find("#subControls input:visible").first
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
            find('[data-mode="api"]').click()
            find("#stability summary").click()
            self.check_view(page, "stability-mobile")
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
            find("#hours").fill("50")
            self.assertTrue(find("#phoneList dl").first.is_visible())
            find('[data-mode="api"]').click()
            find("#hourStability summary").click()
            self.assertEqual(find("#horizonResults li").count(), 3)
            self.check_view(page, "hourly-mobile")
            self.assertEqual(errors, [])
            browser.close()

    def check_view(self, page, name):
        self.assertTrue(page.locator("h1").is_visible())
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        if folder := os.environ.get("TOKENOMICS_SCREENSHOTS"):
            page.screenshot(animations="disabled", path=Path(folder) / f"{name}.png")
