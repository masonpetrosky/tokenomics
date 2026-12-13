# Subscription-Adjusted Tokenomics (≥20% Win Rate Cohort): Per-Model Value Under SemiAnalysis Subsidies

A companion analysis to the [API-cost study](README.md) evaluating all **52 frontier-class Anthropic, Google, and OpenAI model/effort configurations** meeting the dynamic **≥20% implied Elo win-rate threshold vs. the current #1 model** ($S \ge 1431 - 400\log_{10}(4) = 1190.2$ Elo) under **SemiAnalysis's measured monthly API-value-to-price subsidy multiples** (*"Every Plan, Every Model"*, plus `GPT-6.3 Astra` at `3×` the `GPT-6.2 Astra` OpenAI subsidy) using full floating-point costs, shared **$M = 1{,}000$ Rubin Multiple Imputation draws**, and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, inspect 95% MI CIs & `P(Pareto)`, or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost (≥1190 Elo / ≥20% Win Rate)](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the **`$100/month` power-user tier** (`Claude Max $100`, `Google AI Ultra 5x $100`, `ChatGPT Pro 100 $100`) and defining each model's **Effective Subscription Cost** (representing the 100% monthly cap-utilization lower bound) as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{Subscription Subsidy Multiple}}$$

each subscription tier is evaluated across the **exact same $M = 1{,}000$ correlated Rubin MI draws** as [`analyze.py`](analyze.py) on the dynamic **≥20% win-rate cohort** (≥1190.2 Elo today).

On the `$100/mo` tier (averaging **6.8 Pareto configs** per draw, **7** on point estimates; mean frontier $\text{RMSE} = 21.2$ Elo, point $\text{RMSE} = 18.9$ Elo), **Semi-Log** ($1448.2 + 27.1\ln C$) carries **`99.0%`** mean MI Akaike weight (`Box-Cox` `0.4%`, `Shifted Log` `0.5%`).

### Per-Model Subscription Subsidy Multiples (Source: **SemiAnalysis** + `GPT-6.3 Astra` 3× Astra Update)

Monthly API value of each plan's usage limit as a multiple of its price ([`data/subscription_subsidies.xlsx`](data/subscription_subsidies.xlsx)):

| Provider | Model Family | `$20/mo` Tier | `$100/mo` Tier | `$200/mo` Tier | Reference |
| --- | --- | ---: | ---: | ---: | --- |
| **Anthropic** | `Claude Opus 5.5` *(+ Opus 5)* | **58.9×** (`$1.2K`) | **57.3×** (`$5.7K`) | **58.6×** (`$11.7K`) | Pro / Max / Ultra |
| **Anthropic** | `Claude Fable 5.2` *(+ Fable 5.1)* | 1.0× *(not included)* | **12.3×** (`$1.2K`) | **12.3×** (`$2.5K`) | Max / Ultra |
| **Anthropic** | `Claude Sonnet 5.5` | **41.9×** (`$837`) | **42.1×** (`$4.2K`) | **42.7×** (`$8.5K`) | Pro / Max / Ultra |
| **Google AI** | `Gemini 4 Neon` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Hydrogen` *(+ Argon)* | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Carbon` | **8.7×** (`$174`) | **8.7×** (`$869`) | **17.4×** (`$3.5K`) | Pro / Ultra 5x / Ultra 20x |
| **OpenAI** | `GPT-6.3 Astra` | **22.5×** (`$450`)* | **52.8×** (`$5.3K`) | **53.1×** (`$10.6K`) | `3× GPT-6.2 Astra` (Plus Work/Codex / Pro 100 / Pro 200) |
| **OpenAI** | `GPT-6.2 Sol` *(+ Sol/Terra)* | **9.3×** (`$186`) | **21.8×** (`$2.2K`) | **22.4×** (`$4.5K`) | Plus / Pro 100 / Pro 200 |
| **OpenAI** | `GPT-6.2 Astra` *(+ GPT-6 Astra)* | **7.5×** (`$150`)* | **17.6×** (`$1.8K`) | **17.7×** (`$3.5K`) | Plus Work/Codex* / Pro 100 / Pro 200 |

> **Scope note:** Effective subscription cost reflects full monthly cap utilization under SemiAnalysis's workload mix; lighter usage scales effective cost proportionally. `Claude Fable 5.2` is excluded from `$20/mo` Claude Pro and falls back to `1.0×` pay-as-you-go API pricing. \*Because SemiAnalysis did not publish a `$20/mo` ChatGPT Plus figure for Astra (which is available on Plus in Work/Codex rather than standard chat), `$20/mo` Astra is scaled from Pro 100 using SemiAnalysis's measured `GPT-6.2 Sol` Plus-to-Pro-100 ratio (`9.3 / 21.8 = 42.7%` → `7.5×` for `GPT-6.2 Astra`, and `3×` = `22.5×` for `GPT-6.3 Astra`).

---

## Tier Sensitivity: `$20/mo` vs. `$100/mo` vs. `$200/mo`

![Subscription Tier Sensitivity (≥1190 Elo): Top 10 Models across $20, $100, and $200 tiers](outputs/subscription_tier_comparison.png)

| Tier | Mean MI $\text{AIC}_c$ Weights (RMSE) | Key Takeaway | #1 Model vs. Tier Frontier | Frontier Runners-Up |
| --- | --- | --- | --- | --- |
| **`$20/mo`** | **Semi-Log `94.5%`** / Box-Cox `2.7%` / Shifted Log `2.7%` (`37.7` Elo) | `GPT-6.3 Astra` (`22.5×` via Plus Work/Codex) sweeps `#1–#4` (`+29.5` to `+40.4`), ahead of `Claude Opus 5.5` (`58.9×`), while `Claude Fable 5.2` remains excluded (`1.0×`) | **`GPT-6.3 Astra (high)`** (`+40.4 ± 22.3`) | `GPT-6.3 Astra (xhigh)` (`+38.2 ± 21.2`), `GPT-6.3 Astra (medium)` (`+33.8 ± 22.8`) |
| **`$100/mo`** | **Semi-Log `99.0%`** / Shifted Log `0.5%` / Box-Cox `0.4%` (`21.2` Elo) | `GPT-6.3 Astra` (`52.8×`) sweeps `#1–#4` (`high` `+18.6` through `max` `+3.5`), followed closely by `Claude Fable 5.2` (`high` `-10.7`, `medium` `-18.9`) | **`GPT-6.3 Astra (high)`** (`+18.6 ± 15.7`) | `GPT-6.3 Astra (xhigh)` (`+15.3 ± 16.0`), `GPT-6.3 Astra (medium)` (`+14.4 ± 14.3`) |
| **`$200/mo`** | **Semi-Log `97.8%`** / Shifted Log `1.1%` / Box-Cox `1.0%` (`24.6` Elo) | `GPT-6.3 Astra` (`53.1×`) sweeps `#1–#4` (`+6.3` to `+23.9`), followed by `Claude Fable 5.2` (`high` `-12.2`, `medium` `-18.2`) | **`GPT-6.3 Astra (high)`** (`+23.9 ± 18.6`) | `GPT-6.3 Astra (medium)` (`+21.2 ± 18.4`), `GPT-6.3 Astra (xhigh)` (`+19.8 ± 18.1`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 19 | -111.2 | **-101.3** | -117.1 | -10.7 |
| **Google** | 12 | -89.7 | **-112.3** | -111.1 | -66.2 |
| **OpenAI** | 21 | -105.5 | **-112.8** | -140.6 | +18.6 |

---

## Full Subscription-Adjusted Ranking (All 52 Configurations ≥1190.2 Elo, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 3-provider API Rubin MI ranking to the `$100/mo` subscription Rubin MI ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 52 frontier-class (≥20% win rate / ≥1190.2 Elo) configurations ranked relative to the Rubin MI Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | +1 | **GPT-6.3 Astra** | high | $1.41 | 52.8x | $0.0267 | 1368.9 | 1350.5 | **+18.6** | [-13.7, +50.2] | 80.9% | Extrap |
| 2 | +3 | **GPT-6.3 Astra** | xhigh | $1.92 | 52.8x | $0.0364 | 1374.3 | 1359.7 | **+15.3** | [-16.5, +45.2] | 59.8% | Extrap |
| 3 | -2 | **GPT-6.3 Astra** | medium | $0.78 | 52.8x | $0.0147 | 1347.5 | 1332.8 | **+14.4** | [-12.1, +43.3] | 99.8% | Extrap |
| 4 | +5 | **GPT-6.3 Astra** | max | $4.00 | 52.8x | $0.0758 | 1385 | 1381.5 | **+3.5** | [-23.7, +25.5] | 57.2% | Obs |
| 5 | +1 | **Claude Fable 5.2** | high | $4.14 | 12.3x | $0.3368 | 1414.9 | 1426.1 | **-10.7** | [-46.8, +10.8] | 77.6% | Extrap |
| 6 | -3 | **Claude Fable 5.2** | medium | $1.88 | 12.3x | $0.1525 | 1382.8 | 1402.6 | **-18.9** | [-65.2, +14.8] | 33.2% | Extrap |
| 7 | +1 | **Claude Fable 5.2** | xhigh | $6.47 | 12.3x | $0.5263 | 1414.9 | 1439.5 | **-22.5** | [-67.5, +5.9] | 48.7% | Extrap |
| 8 | -4 | **Claude Fable 5.2** | low | $1.56 | 12.3x | $0.1267 | 1372.1 | 1397.1 | **-23.9** | [-70.0, +13.8] | 22.7% | Extrap |
| 9 | +1 | **Claude Fable 5.2** | max | $10.99 | 12.3x | $0.8935 | 1431 | 1455.3 | **-24.3** | [-75.1, +3.0] | 63.3% | Obs |
| 10 | +9 | **GPT-6.3 Astra** | persistent | $10.94 | 52.8x | $0.2072 | 1379.6 | 1411.2 | **-31.3** | [-80.1, +6.1] | 22.0% | Extrap |
| 11 | +3 | **Claude Opus 5.5** | xhigh | $4.47 | 57.3x | $0.0781 | 1349.9 | 1382.2 | **-31.9** | [-78.0, +11.0] | 6.8% | Interp |
| 12 | -5 | **GPT-6.3 Astra** | low | $0.33 | 52.8x | $0.0062 | 1272.5 | 1306.7 | **-33.5** | [-60.1, -4.7] | 100.0% | Extrap |
| 13 | +7 | **Claude Opus 5.5** | max | $7.93 | 57.3x | $0.1384 | 1361 | 1399.5 | **-38.5** | [-68.7, -18.8] | 0.0% | Obs |
| 14 | -2 | **Gemini 4 Neon** | high | $1.56 | 26.1x | $0.0598 | 1307.3 | 1374.3 | **-66.2** | [-118.8, -17.4] | 0.2% | Extrap |
| 15 | 0 | **Gemini 4 Neon** | xhigh | $2.56 | 26.1x | $0.0981 | 1318 | 1389.2 | **-71.2** | [-99.7, -50.9] | 0.0% | Obs |
| 16 | -5 | **Gemini 4 Neon** | medium | $0.84 | 26.1x | $0.0323 | 1280.5 | 1356.0 | **-74.5** | [-124.7, -21.8] | 0.3% | Extrap |
| 17 | +12 | **Claude Opus 5.5** | high | $2.38 | 57.3x | $0.0415 | 1283 | 1363.5 | **-80.5** | [-107.3, -53.1] | 0.0% | Obs |
| 18 | +12 | **Claude Opus 5.5** | medium | $1.74 | 57.3x | $0.0303 | 1261.6 | 1354.1 | **-92.1** | [-141.6, -39.5] | 0.2% | Extrap |
| 19 | +3 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 26.1x | $0.0582 | 1266 | 1373.6 | **-107.6** | [-133.8, -83.1] | 0.0% | Obs |
| 20 | -2 | **Gemini 4 Hydrogen** | high | $0.94 | 26.1x | $0.0361 | 1249.9 | 1359.3 | **-108.9** | [-164.8, -53.6] | 0.1% | Extrap |
| 21 | -5 | **Gemini 4 Carbon** | high | $2.23 | 8.7x | $0.2563 | 1309 | 1418.0 | **-109.0** | [-142.9, -88.3] | 0.0% | Obs |
| 22 | -9 | **Gemini 4 Neon** | low | $0.42 | 26.1x | $0.0160 | 1221.5 | 1335.2 | **-113.3** | [-167.7, -56.8] | 1.7% | Extrap |
| 23 | -6 | **Gemini 4 Carbon** | medium | $1.92 | 8.7x | $0.2209 | 1298.3 | 1413.6 | **-115.5** | [-167.3, -65.7] | 0.0% | Extrap |
| 24 | +10 | **Claude Sonnet 5.5** | xhigh | $2.24 | 42.1x | $0.0533 | 1253.1 | 1370.9 | **-117.1** | [-163.9, -70.7] | 0.0% | Interp |
| 25 | +12 | **Claude Sonnet 5.5** | max | $4.91 | 42.1x | $0.1166 | 1276 | 1394.4 | **-118.4** | [-147.6, -98.6] | 0.0% | Obs |
| 26 | -1 | **GPT-6.1 Terra** | max | $0.97 | 21.8x | $0.0445 | 1237 | 1365.6 | **-128.6** | [-154.9, -101.8] | 0.0% | Obs |
| 27 | +4 | **GPT-6.1 Sol** | max | $1.16 | 21.8x | $0.0532 | 1236 | 1370.9 | **-134.9** | [-160.7, -109.7] | 0.0% | Obs |
| 28 | +5 | **Claude Sonnet 5.5** | high | $1.01 | 42.1x | $0.0240 | 1212 | 1347.1 | **-135.1** | [-165.7, -103.6] | 0.0% | Obs |
| 29 | -1 | **GPT-6.1 Sol** | xhigh | $0.80 | 21.8x | $0.0365 | 1223.3 | 1359.5 | **-135.8** | [-184.2, -89.7] | 0.0% | Interp |
| 30 | +5 | **Claude Opus 5.5** | low | $0.76 | 57.3x | $0.0132 | 1191.9 | 1329.5 | **-136.2** | [-189.7, -76.7] | 0.7% | Extrap |
| 31 | -4 | **Gemini 4 Carbon** | low | $2.08 | 8.7x | $0.2391 | 1276.8 | 1416.1 | **-138.9** | [-197.3, -89.8] | 0.0% | Extrap |
| 32 | -6 | **GPT-6.1 Sol** | high | $0.66 | 21.8x | $0.0303 | 1214.9 | 1353.9 | **-139.2** | [-183.4, -87.2] | 0.1% | Interp |
| 33 | -10 | **Gemini 4 Hydrogen** | medium | $0.44 | 26.1x | $0.0167 | 1196.3 | 1336.3 | **-140.0** | [-192.7, -86.9] | 0.2% | Extrap |
| 34 | -2 | **Gemini 4 Argon** | high | $1.23 | 26.1x | $0.0471 | 1227 | 1367.3 | **-140.3** | [-166.1, -114.0] | 0.0% | Obs |
| 35 | -14 | **GPT-6.1 Terra** | xhigh | $0.43 | 21.8x | $0.0195 | 1199.6 | 1340.9 | **-140.6** | [-189.1, -89.1] | 0.1% | Interp |
| 36 | -12 | **GPT-6.1 Sol** | medium | $0.46 | 21.8x | $0.0211 | 1198 | 1343.3 | **-145.3** | [-177.3, -112.3] | 0.0% | Obs |
| 37 | +1 | **GPT-6 Astra** | high | $3.77 | 17.6x | $0.2141 | 1259.3 | 1412.5 | **-153.6** | [-205.4, -103.2] | 0.0% | Extrap |
| 38 | +3 | **GPT-6 Astra** | xhigh | $4.21 | 17.6x | $0.2392 | 1259.3 | 1416.0 | **-155.9** | [-210.8, -105.0] | 0.0% | Extrap |
| 39 | +8 | **GPT-6 Astra** | max | $6.84 | 17.6x | $0.3886 | 1270 | 1430.4 | **-160.4** | [-200.8, -137.8] | 0.0% | Obs |
| 40 | +5 | **Claude Fable 5.1** | xhigh | $7.75 | 12.3x | $0.6302 | 1283.4 | 1445.1 | **-161.1** | [-224.0, -110.3] | 0.0% | Extrap |
| 41 | -5 | **Gemini 4 Argon** | medium | $1.48 | 26.1x | $0.0566 | 1210.9 | 1372.6 | **-162.2** | [-216.1, -112.0] | 0.0% | Extrap |
| 42 | 0 | **GPT-6 Astra** | medium | $3.22 | 17.6x | $0.1832 | 1243.2 | 1407.8 | **-164.1** | [-212.3, -112.5] | 0.0% | Extrap |
| 43 | -4 | **GPT-6.2 Astra** | xhigh | $2.36 | 17.6x | $0.1344 | 1231.0 | 1398.6 | **-167.9** | [-219.7, -117.0] | 0.0% | Extrap |
| 44 | 0 | **Claude Fable 5.1** | high | $5.57 | 12.3x | $0.4526 | 1267.3 | 1435.4 | **-168.2** | [-225.3, -120.6] | 0.0% | Extrap |
| 45 | +6 | **Claude Fable 5.1** | max | $9.13 | 12.3x | $0.7423 | 1278 | 1449.8 | **-171.8** | [-219.9, -145.5] | 0.0% | Obs |
| 46 | -6 | **GPT-6.2 Astra** | high | $1.98 | 17.6x | $0.1124 | 1220.3 | 1393.7 | **-173.6** | [-224.3, -125.1] | 0.0% | Extrap |
| 47 | +2 | **GPT-6.2 Astra** | max | $3.60 | 17.6x | $0.2045 | 1231 | 1411.2 | **-180.2** | [-212.2, -160.3] | 0.0% | Obs |
| 48 | -2 | **Claude Fable 5.1** | medium | $4.22 | 12.3x | $0.3431 | 1245.8 | 1426.9 | **-180.5** | [-238.6, -132.8] | 0.0% | Extrap |
| 49 | -6 | **GPT-6.2 Astra** | medium | $1.58 | 17.6x | $0.0899 | 1204.2 | 1386.8 | **-182.1** | [-233.5, -134.5] | 0.0% | Extrap |
| 50 | -2 | **GPT-6 Astra** | low | $1.78 | 17.6x | $0.1011 | 1195.0 | 1390.1 | **-194.2** | [-246.6, -145.8] | 0.0% | Extrap |
| 51 | -1 | **Claude Fable 5.1** | low | $3.46 | 12.3x | $0.2813 | 1224.4 | 1421.0 | **-195.2** | [-254.6, -144.0] | 0.0% | Extrap |
| 52 | 0 | **Claude Opus 5** | max | $6.68 | 57.3x | $0.1166 | 1197 | 1394.4 | **-197.4** | [-226.6, -177.5] | 0.0% | Obs |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API MI workbook, Subscription MI workbook, all charts & docs/index.html
```
