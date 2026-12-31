"""Recalculate what the page tells visitors from the raw records, in every view."""

import json
import math
import os
import re
import unittest
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from tokenomics.config import ROOT

CHANNEL = os.environ.get("TOKENOMICS_BROWSER")
PAGE = Path(os.environ.get("TOKENOMICS_PAGE", ROOT / "docs/index.html"))
MONTH_HOURS = 730


def half_up(n, digits):
    return n.quantize(Decimal(1).scaleb(-digits), ROUND_HALF_UP)


def fixed(n, digits):
    """Match JavaScript's toFixed, which rounds the exact binary value."""
    return str(half_up(Decimal(float(n)), digits))


def local(n, digits):
    """Match toLocaleString, which rounds the shortest decimal."""
    return f"{half_up(Decimal(repr(float(n))), digits):,}"


def whole(n):
    return local(n, 1).removesuffix(".0") if n < 10 else local(n, 0)


def price(n):
    return "$" + (local(n, 2) if n >= 0.1 or n == 0 else f"{n:#.2g}")


def entered(n):
    """Show an amount the visitor typed, with up to four decimals when it is small."""
    text = local(n, 4 if n < 0.1 else 3 if n < 1 else 2)
    whole_part, decimals = text.split(".")
    return f"${whole_part}.{decimals.rstrip('0').ljust(2, '0')}"


def shown(n):
    return float(price(n).strip("$").replace(",", ""))


def token_count(n):
    step = 10 ** max(0, math.floor(math.log10(n)) - 2)
    up = math.ceil(n / step) * step
    return f"{up / 1e6:,g} million" if up >= 1e6 else f"{up:,}"


def points(gap):
    n = math.floor(gap + 0.5)
    return "Less than 1 point" if gap < 1 else f"{n} point" + ("s" if n != 1 else "")


def name(r):
    effort = {"xhigh": "xHigh", "unspecified": ""}.get(r["effort"], r["effort"].capitalize())
    return f"{r['model']} {effort}".strip()


def views(market):
    for mode in ["api", *market["tiers"]]:
        for score in ["aa", "arena", "measured"]:
            for basis in ["task", "hour"]:
                yield mode, score, basis


def rank(market, mode, score, basis, mults=None):
    """Rank one view from the raw prices, scores, fees and allowances."""
    source = market if score == "aa" else market[score]
    hour, plan = basis == "hour", mode != "api"
    slope = (source["hourly"] if hour else source)["slope"]
    mults = mults or (market["tiers"][mode] if plan else {})
    rows = []
    for r in source["records"]:
        use = r["usage"]
        if (hour and not use) or (plan and (not r["plan"] or r["extra"])):
            continue
        fee = r["fees"][mode] if plan else None
        mult = mults[r["family"]] if fee is not None else 1
        cost = (use["taskUSD"] * 3600 / use["seconds"] if hour else r["api_cost"]) / mult
        row = dict(r, fee=fee, mult=mult, cost=cost, v=r["score"] - slope * math.log2(cost))
        row["dollars"] = use["taskUSD"] * 3600 / use["seconds"] if use else None
        row["tokens"] = use["output"] * 3600 / use["seconds"] if use else None
        if fee is not None:
            row["tasks"] = fee * mult / (use["taskUSD"] if hour else r["api_cost"])
            row["hours"] = fee * mult / row["dollars"] if use else None
        rows.append(row)
    return sorted(rows, key=lambda r: -r["v"])


@unittest.skipUnless(CHANNEL, "Set TOKENOMICS_BROWSER to run Playwright")
class AnswerTests(unittest.TestCase):
    def setUp(self):
        from playwright.sync_api import sync_playwright

        playwright = sync_playwright().start()
        self.addCleanup(playwright.stop)
        browser = playwright.chromium.launch(channel=None if CHANNEL == "chromium" else CHANNEL)
        self.addCleanup(browser.close)
        self.page = browser.new_page()
        self.page.set_default_timeout(5000)
        self.page.route(
            "https://cdn.plot.ly/**",
            lambda route: route.fulfill(content_type="application/javascript", body=""),
        )
        self.page.goto(PAGE.as_uri())
        self.page.evaluate("for (const id of ['customize', 'why']) document.getElementById(id).open = true")
        self.market = json.loads(self.page.locator("#market-data").text_content())

    def show(self, mode, score, basis):
        self.page.locator(f'[data-mode="{mode}"]').click()
        self.page.locator("#scoreSource").select_option(score)
        self.page.locator("#costBasis").select_option(basis)

    def text(self, selector):
        return " ".join(self.page.locator(selector).inner_text().split())

    def assert_facts(self, text, *facts):
        """Require every fact in order, and no number that the facts leave unexplained."""
        rest, at = "", 0
        for fact in facts:
            if not fact:
                continue
            found = re.compile(rf"(?<![\d.,$]){re.escape(fact)}(?!\d|[.,]\d)").search(text, at)
            self.assertTrue(found, f"{fact!r} is missing or out of order in {text!r}")
            rest += text[at : found.start()] + "|"
            at = found.end()
        self.assertNotRegex(rest + text[at:], r"\d", f"Unexplained number in {text!r}")

    @staticmethod
    def source_facts(r):
        measured = r.get("source") == "Measured" and r["interval"]
        return [r["interval"].removeprefix("Reported CI ")] if measured else []

    def test_cards(self):
        """Every name and number on the cards, and in the caution, chart title and assumptions."""
        market = self.market
        for mode, score, basis in views(market):
            with self.subTest(mode=mode, score=score, basis=basis):
                self.show(mode, score, basis)
                rows = rank(market, mode, score, basis)
                self.assertEqual(self.text("#kpiTopModel"), name(rows[0]))
                self.assert_facts(self.text("#chartTitle"), name(rows[0]), price(rows[0]["cost"]))
                check = self.check_api_cards if mode == "api" else self.check_plan_cards
                check(rows, mode, score, basis)

    def check_api_cards(self, rows, mode, score, basis):
        top, hour = rows[0], basis == "hour"
        source = self.market if score == "aa" else self.market[score]

        def describe(r):
            each = [price(r["usage"]["taskUSD"])] if hour else []
            return [fixed(r["score"], 1), price(r["cost"]), *each, *self.source_facts(r)]

        def compare(r):
            if r["id"] == top["id"]:
                return []
            ratio = r["cost"] / top["cost"]
            less = f"{math.floor(100 * (1 - ratio) + 0.5)}%"
            return [
                points(abs(r["score"] - top["score"])),
                fixed(ratio, 1 if ratio < 10 else 0) + "×" if ratio > 1 else less,
            ]

        best = max(rows, key=lambda r: (r["score"], -r["cost"]))
        self.assert_facts(self.text("#kpiTopSub"), *describe(top))
        lead = self.text("#kpiCompare")
        if best["id"] == top["id"]:
            self.assertEqual(lead, "It also has the highest quality in this view.")
        elif best["cost"] > top["cost"]:
            saving = 1 - top["cost"] / best["cost"]
            percent = "over 99%" if saving > 0.99 else f"{math.floor(100 * saving + 0.5)}%"
            self.assert_facts(lead, points(best["score"] - top["score"]), name(best), percent)
        self.assertEqual(self.text("#kpiScore"), name(best))
        self.assert_facts(self.text("#kpiScoreSub"), *describe(best))
        self.assert_facts(self.text("#kpiScoreGap"), *compare(best))
        limit = 1 if hour else 0.1
        cheap = [r for r in rows if r["cost"] < limit]
        self.assert_facts(self.text("#cheapTitle"), f"${limit:.2f}")
        if cheap:
            pick = max(cheap, key=lambda r: (r["score"], -r["cost"]))
            self.assertEqual(self.text("#kpiCheap"), name(pick))
            self.assert_facts(self.text("#kpiCheapSub"), *describe(pick))
            self.assert_facts(self.text("#kpiCheapGap"), *compare(pick))
        else:
            self.assertEqual(self.text("#kpiCheap"), "—")
        estimate = [name(top)] if top.get("source", "Measured") != "Measured" else []
        if hour:
            self.assertTrue(self.text("#caution").startswith("Hourly cost favors slower models"))
            names = {r["id"]: name(r) for r in source["records"]}
            main, *others = source["horizons"]
            changes = {}
            for h in others:
                if not set(h["winners"]) & set(main["winners"]):
                    winner = " / ".join(names[i] for i in h["winners"])
                    changes.setdefault(winner, []).append(f"${h['low']:g}–${h['high']:g}")
            facts = [fact for winner, ranges in changes.items() for fact in [winner, *ranges]]
            self.assert_facts(self.text("#caution"), *facts, *estimate)
            each = [
                fixed(3600 / top["usage"]["seconds"], 2),
                price(top["usage"]["taskUSD"]),
            ]
        else:
            gap = [name(rows[1]), fixed(top["v"] - rows[1]["v"], 1)]
            tests = []
            if score == "aa":
                note = self.page.locator("#stabilityNote")
                tests = [name(top), note.get_attribute("data-wins"), note.get_attribute("data-tests")]
            self.assert_facts(self.text("#caution"), *gap, *tests, *estimate)
            each = []
        self.check_assumptions(rows, each)

    def check_plan_cards(self, rows, mode, score, basis):
        top, hour = rows[0], basis == "hour"
        plans = self.market["planNames"][mode]
        paid = [r for r in rows if r["fee"] is not None]

        def hours(r):
            agents = math.floor(r["hours"] / MONTH_HOURS + 0.5)
            return [whole(r["hours"]), *([str(agents)] if agents > 1 else [])]

        def tasks(r):
            return [whole(r["tasks"])]

        def change(r, key):
            ratio = r[key] / top[key]
            if ratio >= 2:
                return [fixed(ratio, 1) + "×"]
            percent = math.floor(100 * abs(ratio - 1) + 0.5)
            return [] if abs(ratio - 1) < 0.005 else [f"{percent}% {'more' if ratio > 1 else 'fewer'}"]

        def compare(r):
            if r["id"] == top["id"] or top["fee"] is None:
                return []
            gap = abs(r["score"] - top["score"])
            by_hour = change(r, "hours") if hour else []
            return [points(gap) if gap >= 1 else "", *by_hour, *change(r, "tasks")]

        quality = [fixed(top["score"], 1), *self.source_facts(top)]
        rival = next((r for r in paid if r["provider"] != top["provider"]), None)
        if top["fee"] is None:
            self.assertEqual(self.text("#kpiPlan"), "Pay per use")
            self.assert_facts(self.text("#kpiCompare"), price(top["cost"]))
            self.assert_facts(self.text("#kpiTopSub"), *quality)
        else:
            self.assertEqual(self.text("#kpiPlan"), plans[top["provider"]])
            self.assert_facts(self.text("#kpiCompare"), *(hours(top) if hour else tasks(top)))
            other = tasks(top) if hour else hours(top) if top["usage"] else []
            reason = []
            if rival:
                ratio, gap = rival["cost"] / top["cost"], abs(top["score"] - rival["score"])
                percent = math.floor(100 * abs(ratio - 1) + 0.5)
                direction = "more" if ratio > 1 else "fewer"
                amount = fixed(ratio, 1) + "×" if ratio >= 2 else f"{percent}% {direction}"
                reason = [
                    "" if abs(ratio - 1) < 0.005 else amount,
                    plans[rival["provider"]],
                    name(rival),
                    points(gap) if gap >= 1 else "",
                ]
            self.assert_facts(self.text("#kpiTopSub"), *quality, *other, *reason)
        source = self.market if score == "aa" else self.market[score]
        average = sum(r["score"] for r in source["records"]) / len(source["records"])
        best = max(paid, key=lambda r: (r["score"], -r["cost"]))
        most = max((r for r in paid if r["score"] >= average), key=lambda r: r["tasks"])
        for card, r, work in [("kpiScore", best, hours if hour else tasks), ("kpiCheap", most, tasks)]:
            self.assertEqual(self.text("#" + card), name(r))
            self.assertEqual(self.text(f"#{card}Plan"), plans[r["provider"]])
            self.assert_facts(self.text(f"#{card}Sub"), fixed(r["score"], 1), *self.source_facts(r))
            self.assert_facts(self.text(f"#{card}Gap"), *work(r), *compare(r))
        self.check_crossover(rows, mode, score, basis)
        each = []
        if hour:
            each = [fixed(3600 / top["usage"]["seconds"], 2), price(top["usage"]["taskUSD"] / top["mult"])]
        if top["fee"] is not None:
            each += [fixed(top["mult"], 1) + "×", top["allowanceSource"][mode]]
        self.check_assumptions(rows, each)
        leaders = {}
        for r in paid:
            leaders.setdefault(r["provider"], r)
        cells = self.page.locator("#planRows tr").evaluate_all(
            "trs => trs.map(tr => [...tr.children].map(td => td.textContent.trim()))"
        )
        self.assertEqual(len(cells), len(leaders))
        for cell, r in zip(cells, leaders.values(), strict=True):
            self.assertEqual(cell[0], f"{plans[r['provider']]} ${r['fee']}/mo")
            self.assertEqual(cell[1:3], [name(r), fixed(r["score"], 1)])
            if not hour:
                self.assertEqual(cell[3], fixed(r["v"], 1))
            self.assertEqual(cell[4], whole(r["hours"]) if r["hours"] else "—")
            self.assertEqual(cell[5], whole(r["tasks"]))

    def check_crossover(self, rows, mode, score, basis):
        """Rank again on both sides of the stated allowance to see that the winner changes there."""
        top, text = rows[0], self.text("#caution")
        if basis == "hour":
            self.assertTrue(text.startswith("Ranking by hours favors slower models"))
        estimate = [name(top)] if top.get("source", "Measured") != "Measured" else []
        rival = next((r for r in rows if r["family"] != top["family"]), None)
        if top["fee"] is None or not rival:
            self.assert_facts(text, *estimate)
            return
        source = self.market if score == "aa" else self.market[score]
        slope = (source["hourly"] if basis == "hour" else source)["slope"]
        threshold = top["mult"] * 2 ** ((rival["v"] - top["v"]) / slope)
        for factor, winner in [(0.999, rival["id"]), (1.001, top["id"])]:
            mults = {**self.market["tiers"][mode], top["family"]: threshold * factor}
            self.assertEqual(rank(self.market, mode, score, basis, mults)[0]["id"], winner)
        plans = self.market["planNames"][mode]
        same = rival["fee"] is not None and plans[rival["provider"]] == plans[top["provider"]]
        plan = [] if same or rival["fee"] is None else [plans[rival["provider"]]]
        facts = [fixed(top["mult"], 0) + "×", fixed(threshold, 0) + "×", *plan, name(rival)]
        self.assert_facts(text, *facts, *estimate)

    def check_assumptions(self, rows, facts):
        top = rows[0]
        if top.get("source", "Measured") != "Measured":
            observed = next((r for r in rows if r["source"] == "Measured"), None)
            gap = [fixed(top["anchorGap"], 1)] if top.get("anchorGap") else []
            facts = [*facts, *gap, *([name(observed)] if observed else [])]
        self.assert_facts(self.text("#decisionNote"), *facts)

    def test_ranking_table(self):
        """Every row of every view, how many rows are on screen, and how many settings lack timing."""
        for mode, score, basis in views(self.market):
            with self.subTest(mode=mode, score=score, basis=basis):
                self.show(mode, score, basis)
                rows = rank(self.market, mode, score, basis)
                cells = self.page.locator("#tableBody tr").evaluate_all("""trs => trs.map(tr => {
                    const td = tr.children, first = el => el.childNodes[0].textContent.trim();
                    return [td[0].textContent, td[1].textContent, td[3].querySelector("b").textContent,
                        first(td[5]), td[6].querySelector(".price").textContent, td[7].textContent]
                        .map(text => text.replace(/\\s+/g, " ").replace("*", "").trim());
                })""")
                expected = []
                for i, r in enumerate(rows, 1):
                    second = r["usage"]["taskUSD"] if basis == "hour" else r["dollars"]
                    value = fixed(r["v"], 1) if basis == "task" else None
                    second = price(second / r["mult"]) if second else "—"
                    expected.append([str(i), name(r), value, fixed(r["score"], 1), price(r["cost"]), second])
                if basis == "hour":
                    for cell in cells:
                        cell[2] = None
                self.assertEqual(cells, expected)
                self.assert_facts(self.text("#tableMeta"), str(min(20, len(rows))), str(len(rows)))
                untimed = len(rank(self.market, mode, score, "task")) - len(rows)
                self.assert_facts(self.text("#keyText"), *([str(untimed)] if untimed else []))

    def answers(self, cases):
        """Enter each budget and return what the page answers."""
        return self.page.evaluate(
            """cases => cases.map(fields => {
                const el = id => document.getElementById(id);
                for (const [id, value] of Object.entries(fields)) {
                    if (typeof value === "boolean") { if (el(id).checked !== value) el(id).click(); continue; }
                    el(id).value = value;
                    el(id).dispatchEvent(new Event("input", {bubbles: true}));
                }
                return Object.fromEntries(["budgetResult", "paceResult", "scopeCounts", "tableMeta"]
                    .map(id => [id, el(id).textContent.replace(/\\s+/g, " ").trim()]));
            })""",
            cases,
        )

    def test_task_and_hour_budgets(self):
        """The best setting for a budget, and a way forward when nothing fits."""
        for mode, score, basis in views(self.market):
            if mode != "api":
                continue
            self.show(mode, score, basis)
            rows = rank(self.market, mode, score, basis)
            top, costs = rows[0], sorted(r["cost"] for r in rows)
            cheapest = min(rows, key=lambda r: (r["cost"], -r["score"]))
            caps = [0, costs[0] / 2, shown(costs[0]), shown(costs[len(costs) // 2]), shown(top["cost"]), 1e4]
            for cap, answer in zip(caps, self.answers([{"budgetDollars": c} for c in caps]), strict=True):
                with self.subTest(score=score, basis=basis, cap=cap):
                    fits = [r for r in rows if min(r["cost"], shown(r["cost"])) <= cap]
                    if fits:
                        best = max(fits, key=lambda r: (r["score"], -r["cost"]))
                        facts = [entered(cap), name(best), fixed(best["score"], 1)]
                        facts += [price(best["cost"])] if shown(best["cost"]) != cap else []
                    else:
                        facts = [entered(cap), name(cheapest), price(cheapest["cost"])]
                        facts += [fixed(cheapest["score"], 1)]
                    if min(top["cost"], shown(top["cost"])) > cap and (fits or top is not cheapest):
                        facts += [name(top), price(top["cost"])]
                    self.assert_facts(answer["budgetResult"], *facts)

    def test_monthly_hours_api(self):
        self.check_monthly_hours("api")

    def test_monthly_hours_20(self):
        self.check_monthly_hours("sub20")

    def test_monthly_hours_100(self):
        self.check_monthly_hours("sub100")

    def test_monthly_hours_200(self):
        self.check_monthly_hours("sub200")

    def check_monthly_hours(self, tier):
        """No answer may promise hours beyond the budget, the plan's allowance or the token limit."""
        for mode, score, basis in views(self.market):
            if mode != tier:
                continue
            self.show(mode, score, basis)
            plan, rows = mode != "api", rank(self.market, mode, score, basis)
            source = self.market if score == "aa" else self.market[score]
            average = sum(r["score"] for r in source["records"]) / len(source["records"])
            timed = [r for r in rows if r["usage"] and (not plan or r["fee"] is not None)]
            longest = max((r["hours"] for r in timed), default=0) if plan else 0
            budgets = [("usd", 200), ("usd", 20), ("usd", 5000)] if not plan else [("usd", 200)]
            budgets += [("tokens", 10_000_000), ("tokens", 50_000_000), ("tokens", 200_000)]
            # On plans, also ask for slightly more than any setting lasts, so a near miss always comes up.
            wanted = [10, 160, 600, 5000, *([longest + 0.001] if plan else [])]
            cases = [(units, amount, hours) for units, amount in budgets for hours in wanted]
            fields = [
                {"units": units, "tokens" if units == "tokens" else "dollars": amount, "hours": hours}
                for units, amount, hours in cases
            ]
            if not plan:
                self.page.locator("#budget_month").check()
            shown_all = self.answers([{**f, "fitsOnly": False} for f in fields])
            shown_fit = self.answers([{**f, "fitsOnly": True} for f in fields])
            self.answers([{"units": "usd", "fitsOnly": False}])
            for (units, amount, hours), answer, only in zip(cases, shown_all, shown_fit, strict=True):
                with self.subTest(
                    mode=mode, score=score, basis=basis, units=units, amount=amount, hours=hours
                ):
                    lasts = {}
                    for r in timed:
                        limits = [r["hours"]] if plan else []
                        if not plan or units == "tokens":
                            limits.append(amount / r[units.replace("usd", "dollars")])
                        lasts[r["id"]] = min(limits)
                    fits = [r for r in timed if lasts[r["id"]] >= hours]
                    self.assert_facts(only["tableMeta"], str(min(20, len(fits))), str(len(rows)))
                    missing = [str(len(rows) - len(timed))] if len(timed) < len(rows) else []
                    self.assert_facts(answer["scopeCounts"], str(len(fits)), str(len(timed)), *missing)
                    self.check_month(answer["paceResult"], mode, units, hours, timed, fits, lasts, average)

    def check_month(self, text, mode, units, hours, timed, fits, lasts, average):
        plan = mode != "api"
        rate = "tokens" if units == "tokens" else "dollars"

        def who(r):
            return [*([self.market["planNames"][mode][r["provider"]]] if plan else []), name(r)]

        best = max(fits, key=lambda r: (r["score"], -r[rate] / r["mult"])) if fits else None
        if best:
            low = [fixed(average, 0)] if best["score"] < average else []
            facts = [*who(best), whole(hours), fixed(best["score"], 1), *low]
        else:
            facts = [whole(hours)]
        better = [r for r in timed if r not in fits and (not best or r["score"] > best["score"])]
        if better:
            if plan:
                step = max(better, key=lambda r: lasts[r["id"]])
                near = whole(lasts[step["id"]]) == whole(hours)
                needs = ("just under " if near else "about ") + whole(lasts[step["id"]])
            else:
                step = min(better, key=lambda r: r[rate])
                need = step[rate] * hours
                needs = token_count(need) if units == "tokens" else f"${math.ceil(need):,}"
            facts += [*who(step), fixed(step["score"], 1), needs]
        self.assert_facts(text, *facts)


if __name__ == "__main__":
    unittest.main()
