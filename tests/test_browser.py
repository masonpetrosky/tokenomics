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

from .test_answers import token_count, whole

CHANNEL = os.environ.get("TOKENOMICS_BROWSER")


@unittest.skipUnless(CHANNEL, "Set TOKENOMICS_BROWSER to run Playwright")
class BrowserTests(unittest.TestCase):
    @staticmethod
    def open_controls(page, columns=True):
        """Open the options panel. Optionally keep every column visible, including after a reset."""
        page.evaluate(
            "['customize', 'why', 'effortPanel'].forEach(id => document.getElementById(id).open = true)"
        )
        if columns:
            page.evaluate("""() => {
                const show = () => document.querySelectorAll('[id^=col_]').forEach(el => {
                    if (!el.checked) el.click();
                });
                show();
                document.getElementById('resetBtn').addEventListener('click', show);
            }""")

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
            self.open_controls(page)
            page.locator('[data-mode="sub20"]').click()
            expected = sum(r["plan"] and not r["extra"] for r in market["records"])
            self.assertEqual(page.locator("#tableBody tr").count(), expected)
            pending[0].fulfill(content_type="application/javascript", body=recorder)
            page.wait_for_function("() => !!window.plot")
            chart = page.evaluate("window.plot")
            self.assertEqual(chart["layout"]["xaxis"]["type"], "log")
            self.assertEqual(chart["layout"]["yaxis"]["range"], [market["yMin"], market["yMax"]])
            # A subscription chart has no fit band, only the ring around the winner.
            self.assertEqual([s["type"] for s in chart["layout"]["shapes"]], ["path"])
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
            page.locator("#budget_month").check()
            page.locator("#hours").fill("120")
            page.locator("#showMore").evaluate("el => el.click()")
            price = row["usage"]["taskUSD"] * 3600 / row["usage"]["seconds"]
            self.assertIn(f"${price * 120:,.0f}", page.locator("#tableBody").inner_text())
            self.assertIn("per hour", hourly["layout"]["xaxis"]["title"])
            self.assertEqual(hourly["layout"]["shapes"][0]["x1"], 100)
            self.assertEqual(page.locator("#budgetCap").get_attribute("data-limit"), "10000")
            self.assertIn("Vs. line", page.locator("th[data-sort=sae]").inner_text())
            self.assertGreater(price, 0)

            expected = arena["hourly"]["intercept"] + arena["hourly"]["slope"] * math.log2(row["hourCost"])
            signed = f"{row['score'] - expected:+.1f}".replace("-", "−")
            self.assertIn(signed, page.locator("#tableBody").inner_text())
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
            self.open_controls(page)
            find("#chart .point").first.wait_for()
            # Until someone sets a budget, the answer names the winner.
            self.assertIn(find("#kpiTopModel").inner_text(), find("#budgetResult").inner_text())
            self.check_labels(page)
            self.assertIn("per task", find("#chart .xtitle").text_content())
            records = json.loads(find("#market-data").text_content())["records"]
            self.assertEqual(find("#chart .point").count(), len(records))
            fit = find("#fitExplanation").inner_text()
            # Every price the page shows is enough to buy the setting beside it.
            refused = page.evaluate("""() => currentRows.filter(r => {
                const cap = shownPrice(r.api_cost), best = affordable(currentRows, cap);
                return best.score < r.score || fmtPrice(cap) !== fmtPrice(r.api_cost);
            }).map(nameOf)""")
            self.assertEqual(refused, [])
            for amount in ["0.05", "0.07", "0.08", "1.10", "1.103", "1.11"]:
                find("#budgetDollars").fill(amount)
                shown = [float(page.evaluate("p => shownPrice(p)", r["api_cost"])) for r in records]
                options = [
                    r for r, p in zip(records, shown, strict=True) if min(p, r["api_cost"]) <= float(amount)
                ]
                if options:
                    winner = max(options, key=lambda r: (r["score"], -r["api_cost"]))
                    actual = find("#budgetResult").inner_text().lower()
                    self.assertIn(winner["model"].lower(), actual)
                    self.assertIn(winner["effort"], actual)
                else:
                    self.assertIn("Nothing fits", find("#budgetResult").inner_text())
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
            # With no providers, the empty chart offers a way back.
            for box in find(".prov-chk:visible").all():
                box.uncheck()
            find("#chart button").click()
            self.assertEqual(find("#chart .point").count(), len(records))
            find("#resetBtn").click()
            find('[data-mode="sub100"]').click()
            self.assertIn("3× GPT-6.2 Astra", find("#decisionNote").inner_text())
            key = next(r["family"] for r in records if r["model"] == "GPT-6.3 Astra")
            find("#subControls summary").click()
            find("#sl_" + key).press("ArrowRight")
            self.assertIn("Custom allowance", find("#decisionNote").inner_text())
            # A custom allowance survives a visit to another view.
            custom = find("#sl_" + key).input_value()
            find('[data-mode="api"]').click()
            find('[data-mode="sub100"]').click()
            self.assertEqual(find("#sl_" + key).input_value(), custom)
            self.assertIn("your custom allowance", find("#caution").inner_text())
            find('.prov-chk[value="Google"]').uncheck()
            find("#hours").fill("12")
            find("#searchBox").fill("Muse")
            find("#shareBtn").click()
            url = find("#scenarioUrl").input_value()
            selectors = ["#kpiTopModel", "#scopeCounts", "#tableMeta", "#decisionNote"]
            expected = [find(s).inner_text() for s in selectors]
            page.goto(url)
            self.open_controls(page, columns=False)
            self.assertTrue(find("#col_duration").is_checked())
            self.assertEqual([find(s).inner_text() for s in selectors], expected)
            self.assertFalse(find('.prov-chk[value="Google"]').is_checked())
            self.assertEqual(find("#searchBox").input_value(), "Muse")
            find("#resetBtn").click()
            self.assertIn("3× GPT-6.2 Astra", find("#decisionNote").inner_text())
            self.assertTrue(find('.prov-chk[value="Google"]').is_checked())
            self.assertEqual(errors, [])
            browser.close()

    def test_phone_chart(self):
        from playwright.sync_api import sync_playwright
        from plotly.offline import get_plotlyjs

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel=None if CHANNEL == "chromium" else CHANNEL)
            context = browser.new_context(
                viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, device_scale_factor=2
            )
            page = context.new_page()
            page.set_default_timeout(8000)
            bundle = get_plotlyjs()
            page.route(
                "https://cdn.plot.ly/**",
                lambda route: route.fulfill(body=bundle, content_type="application/javascript"),
            )
            page.goto((ROOT / "docs/index.html").as_uri())
            find = page.locator
            find("#chart .point").first.wait_for()
            self.assertEqual(find("#chart .modebar-btn").count(), 0)
            self.assertEqual(find("#chart").get_attribute("role"), "img")
            self.assertIn("leads on value", find("#chart").get_attribute("aria-label"))

            self.check_labels(page)
            # A real swipe over the plot scrolls the page and leaves the axes alone.
            find("#chart").evaluate("el => el.scrollIntoView({block: 'center'})")
            box = find("#chart").bounding_box()
            limits = "() => [...document.getElementById('chart').layout.yaxis.range]"
            before, start = page.evaluate(limits), page.evaluate("scrollY")
            touch = context.new_cdp_session(page)
            for step in range(11):
                point = {"x": 200, "y": box["y"] + 250 - 20 * step}
                kind = "touchMove" if step else "touchStart"
                touch.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [point]})
                page.wait_for_timeout(16)
            touch.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            page.wait_for_timeout(300)
            self.assertGreater(page.evaluate("scrollY"), start + 100)
            self.assertEqual(page.evaluate(limits), before)

            # Every tooltip fits inside the plot.
            find("#chart").evaluate("el => el.scrollIntoView({block: 'center'})")
            clipped = page.evaluate("""async () => {
                const chart = document.getElementById('chart'), frame = chart.getBoundingClientRect();
                const bad = [];
                for (let curve = 2; curve < chart.data.length; curve++) {
                    for (let point = 0; point < chart.data[curve].x.length; point++) {
                        Plotly.Fx.hover(chart, [{curveNumber: curve, pointNumber: point}]);
                        const tip = chart.querySelector('.hovertext');
                        const box = tip && tip.getBoundingClientRect();
                        if (!box || box.left < frame.left - 1 || box.right > frame.right + 1)
                            bad.push(chart.data[curve].text[point]);
                    }
                }
                return bad;
            }""")
            self.assertEqual(clipped, [])

            self.open_controls(page, columns=False)
            # The effort comparison fits without sideways scrolling and skips missing efforts.
            self.assertLessEqual(*find(".effort-wrap").evaluate("el => [el.scrollWidth, el.clientWidth]"))
            self.assertNotIn("—", find("#effortTable").inner_text())
            self.assertIn("Value", find("#phoneList .entry-value").first.inner_text())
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
            self.open_controls(page)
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
            # A plan has to cover the hours itself, so separately billed settings never count.
            timed = [
                r for r in m["measured"]["records"] if r["usage"] and r["fees"]["sub20"] and not r["extra"]
            ]
            fits = [
                r
                for r in timed
                if r["usage"]["output"] * 3600 / r["usage"]["seconds"] <= 10000000
                and r["fees"]["sub20"] * m["tiers"]["sub20"][r["family"]] >= r["hourCost"]
            ]
            expected = f"{len(fits)} of the {len(timed)} settings with timing data cover these hours."
            self.assertIn(expected, find("#scopeCounts").inner_text())
            self.assertNotIn("Separate API", find("#paceResult").inner_text())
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
            if find("#showMore").is_visible():
                find("#showMore").click()
            self.assertNotIn("Separate API", find("#phoneList").inner_text())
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
            self.check_first_view(page)
            self.open_controls(page)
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
            # Hiding a provider reranks the rest, and the page says so.
            find('.prov-chk[value="OpenAI"]').uncheck()
            self.assertEqual(find("#tableBody tr td").first.inner_text(), "1")
            self.assertIn("only the providers you selected", find("#rankingKey").inner_text())
            self.assertTrue(find("#stabilityNote").inner_text().startswith("Across all providers, "))
            self.assertNotIn("GPT-6.3 Astra", find("#caution").inner_text())
            find('.prov-chk[value="OpenAI"]').check()
            self.assertFalse(find("#stabilityNote").inner_text().startswith("Across"))
            find("#scoreSource").select_option("arena")
            leader = json.loads(find("#market-data").text_content())["arena"]["records"][0]
            self.assertIn("1000 in July 2026", find("#arenaIntro").inner_text())
            self.assertIn(
                "Measured by Arena" if leader["source"] == "Measured" else "Estimated from its other efforts",
                find("#kpiTopSub").inner_text(),
            )
            if leader["interval"]:
                self.assertIn(leader["interval"], find("#tableBody tr").first.inner_text())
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
            self.assertIn(f"{whole(200 / rate)} h", find("#tableBody").inner_text())
            find("#budget_month").check()
            find("#hours").fill("100000000")
            find("#fitsOnly").check()
            self.assertIn("No matching", find("#tableBody").inner_text())
            find("#hours").fill(str(100 / rate))
            self.assertIn(f"${rate:,.2f}", find("#tableBody").inner_text())
            find("#fitsOnly").uncheck()
            find("#units").select_option("tokens")
            tokens = sample["usage"]["output"] * 3600 / sample["usage"]["seconds"]
            self.assertIn(f"{token_count(tokens)} tok", find("#tableBody").inner_text())
            find("#resetBtn").click()
            self.assertEqual(find("#units").input_value(), "usd")
            summary = find("#kpiTopModel").inner_text()
            efforts = find("#effortTable").text_content()
            find("#budget_month").check()
            find("#fitsOnly").check()
            count = sum(bool(r["usage"]) and r["hourCost"] * 160 <= 200 for r in records)
            self.assertEqual(find("#tableBody tr").count(), count)
            find("#hours").fill("100000000")
            self.assertIn("No matching", find("#tableBody").inner_text())
            self.assertEqual(find("#kpiTopModel").inner_text(), summary)
            self.assertEqual(find("#effortTable").text_content(), efforts)
            find("#resetBtn").click()
            # Switching back to a task budget clears the monthly filter.
            find("#budget_month").check()
            find("#fitsOnly").check()
            find("#budget_task").check()
            self.assertEqual(find("#tableBody tr").count(), len(records))
            find("#budgetCap").press("End")
            self.assertEqual(
                float(find("#budgetDollars").input_value()),
                float(find("#budgetCap").get_attribute("data-limit")) / 100,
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
            self.assertIn(f"{whole(high)} h", find("#tableBody").inner_text())
            find("#hours").fill(str((high + power) / 2))
            find("#fitsOnly").check()
            self.assertIn("No matching", find("#tableBody").inner_text())
            find('[data-mode="sub100"]').click()
            self.assertIn(f"{whole(power)} h", find("#tableBody").inner_text())
            self.assertIn("would win", find("#caution").inner_text())
            self.assertIn("would win", find("#confidence").inner_text())
            self.assertIn(
                "coding tasks", find("#tableBody td[data-col=duration]").first.get_attribute("title")
            )
            find('[data-mode="sub20"]').click()
            find("#resetBtn").click()
            count = sum(r["plan"] and not r["extra"] for r in records)
            self.assertEqual(find("#tableBody tr").count(), count)
            self.assertFalse(find("#extraNote").is_visible())
            find("#extraPlans").check()
            self.assertEqual(find("#tableBody tr").count(), sum(r["plan"] for r in records))
            self.assertTrue(find("#extraNote").is_visible())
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

    def check_labels(self, page):
        """Every label avoids all points, starts its line at its own point, and every view fits the page."""
        problems = page.evaluate("""async () => {
            const chart = document.getElementById('chart'), bad = [];
            const pick = (id, value) => {
                const el = document.getElementById(id);
                el.value = value;
                el.dispatchEvent(new Event('change', {bubbles: true}));
            };
            for (const mode of ['sub20', 'sub100', 'sub200', 'api'])
                for (const score of ['arena', 'measured', 'aa'])
                    for (const basis of ['hour', 'task']) {
                        document.querySelector(`[data-mode="${mode}"]`).click();
                        pick('scoreSource', score);
                        pick('costBasis', basis);
                        const view = [mode, score, basis].join(' ');
                        if (document.documentElement.scrollWidth > innerWidth) bad.push(view + ' overflows');
                        const points = [...chart.querySelectorAll('.point')].map(el => {
                            const b = el.getBoundingClientRect();
                            return [b.x + b.width / 2, b.y + b.height / 2];
                        });
                        const rings = chart.layout.shapes.filter(s => s.type === 'path');
                        if (rings.length !== currentRows.filter(r => r.rank === 1).length) bad.push(view + ' ring');
                        // The ring is round and centered on the winner's marker.
                        const ring = [...chart.querySelectorAll('.shapelayer path')].at(-1).getBoundingClientRect();
                        const xa = chart._fullLayout.xaxis, ya = chart._fullLayout.yaxis, frame = chart.getBoundingClientRect();
                        const dx = ring.x + ring.width / 2 - frame.x - xa._offset - xa.d2p(currentRows[0].eff_cost);
                        const dy = ring.y + ring.height / 2 - frame.y - ya._offset - ya.d2p(currentRows[0].score);
                        if (Math.abs(ring.width - ring.height) > 1 || Math.hypot(dx, dy) > 1.5) bad.push(view + ' ring off center');
                        const caution = document.getElementById('caution').textContent;
                        if (!caution) bad.push(view + ' states no uncertainty');
                        if (!document.getElementById('reliability').offsetHeight) bad.push(view + ' hides reliability');
                        const labels = chart.layout.annotations;
                        if (!labels.length) bad.push(view + ' has no labels');
                        for (const label of labels) {
                            const name = label.text.replace(/<[^>]*>/g, '');
                            if (!currentRows.some(r => Math.log10(r.eff_cost) === label.x && r.score === label.y &&
                                (r.model + ' ' + effortLabel(r.effort)).trim() === name)) bad.push(view + ' misplaces ' + name);
                        }
                        for (const el of chart.querySelectorAll('.annotation-text-g')) {
                            const b = el.getBoundingClientRect();
                            if (points.some(([x, y]) => x > b.left && x < b.right && y > b.top && y < b.bottom))
                                bad.push(view + ' covers a point with ' + el.textContent);
                        }
                    }
            return bad;
        }""")
        self.assertEqual(problems, [])

    def check_first_view(self, page):
        """The default page shows seven columns, 20 rows, their true count and rounded prices."""
        find, total = page.locator, page.locator("#tableBody tr").count()
        self.assertFalse(find("#scoreSource").is_visible())
        self.assertEqual(find("#rankTable th:visible").count(), 7)
        self.assertEqual(find("#tableBody tr:visible").count(), 20)
        self.assertEqual(find("#tableMeta").inner_text(), f"Showing 20 of {total} settings")
        self.assertNotIn("min $", find("main").inner_text())
        self.assertIn("exactly $", find("#tableBody .price").first.get_attribute("title"))
        find("#showMore").click()
        self.assertEqual(find("#tableBody tr:visible").count(), total)
        self.assertEqual(find("#tableMeta").inner_text(), f"Showing {total} of {total} settings")
        find("#showMore").click()
        self.assertEqual(find("#tableBody tr:visible").count(), 20)
        page.set_viewport_size({"width": 390, "height": 844})
        self.assertEqual(find("#phoneList details:visible").count(), 10)
        self.assertEqual(find("#tableMeta").inner_text().strip(), f"10 of {total}")
        find("#showMore").click()
        self.assertEqual(find("#phoneList details:visible").count(), 30)
        self.assertEqual(find("#tableMeta").inner_text().strip(), f"30 of {total}")
        page.set_viewport_size({"width": 1366, "height": 850})
        self.open_controls(page, columns=False)
        find("#columns summary").click()
        find("#col_duration").check()
        self.assertEqual(find("#rankTable th:visible").count(), 8)
        find("#resetBtn").click()
        self.assertEqual(find("#rankTable th:visible").count(), 7)

    def check_view(self, page, name):
        self.assertTrue(page.locator("h1").is_visible())
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        if folder := os.environ.get("TOKENOMICS_SCREENSHOTS"):
            page.screenshot(animations="disabled", path=Path(folder) / f"{name}.png")
