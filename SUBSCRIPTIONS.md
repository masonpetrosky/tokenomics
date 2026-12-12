# Subscription-Adjusted Tokenomics (1200+ Elo): Per-Model Value Under SemiAnalysis Subsidies

A companion analysis to the [API-cost study](README.md) evaluating all **46 frontier-class (≥1200 Elo) Anthropic, Google, and OpenAI model/effort configurations** under **SemiAnalysis's measured monthly API-value-to-price subsidy multiples** (*"Every Plan, Every Model"*, plus `GPT-6.3 Astra` at `3×` the `GPT-6.2 Astra` OpenAI subsidy) using full floating-point costs, shared **$M = 1{,}000$ Rubin Multiple Imputation draws**, and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, inspect 95% MI CIs & `P(Pareto)`, or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost (1200+ Elo)](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the **`$100/month` power-user tier** (`Claude Max $100`, `Google AI Ultra 5x $100`, `ChatGPT Pro 100 $100`) and defining each model's **Effective Subscription Cost** (representing the 100% monthly cap-utilization lower bound) as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{Subscription Subsidy Multiple}}$$

each subscription tier is evaluated across the **exact same $M = 1{,}000$ correlated Rubin MI draws** as [`analyze.py`](analyze.py) on the **1200+ Elo cohort** (excluding sub-1200 micro-models so the diminishing-returns frontier isn't distorted by ultra-cheap toy tiers).

On the `$100/mo` tier (averaging **6.7 Pareto configs** per draw, **7** on point estimates; mean frontier $\text{RMSE} = 21.1$ Elo, point $\text{RMSE} = 18.9$ Elo), **Semi-Log** ($1448.2 + 27.1\ln C$) carries **`99.0%`** mean MI Akaike weight (`Box-Cox` `0.4%`, `Shifted Log` `0.5%`).

### Per-Model Subscription Subsidy Multiples (Source: **SemiAnalysis** + `GPT-6.3 Astra` 3× Astra Update)

Monthly API value of each plan's usage limit as a multiple of its price ([`data/subscription_subsidies.xlsx`](data/subscription_subsidies.xlsx)):

| Provider | Model Family | `$20/mo` Tier | `$100/mo` Tier | `$200/mo` Tier | Reference |
| --- | --- | ---: | ---: | ---: | --- |
| **Anthropic** | `Claude Opus 5.5` | **58.9×** (`$1.2K`) | **57.3×** (`$5.7K`) | **58.6×** (`$11.7K`) | Pro / Max / Ultra |
| **Anthropic** | `Claude Fable 5.2` | 1.0× *(not included)* | **12.3×** (`$1.2K`) | **12.3×** (`$2.5K`) | Max / Ultra |
| **Anthropic** | `Claude Sonnet 5.5` | **41.9×** (`$837`) | **42.1×** (`$4.2K`) | **42.7×** (`$8.5K`) | Pro / Max / Ultra |
| **Google AI** | `Gemini 4 Neon` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Hydrogen` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Carbon` | **8.7×** (`$174`) | **8.7×** (`$869`) | **17.4×** (`$3.5K`) | Pro / Ultra 5x / Ultra 20x |
| **OpenAI** | `GPT-6.3 Astra` | 1.0× *(not included)* | **52.8×** (`$5.3K`) | **53.1×** (`$10.6K`) | `3× GPT-6.2 Astra` (Pro 100 / Pro 200) |
| **OpenAI** | `GPT-6.2 Sol` *(+ Sol/Terra)* | **9.3×** (`$186`) | **21.8×** (`$2.2K`) | **22.4×** (`$4.5K`) | Plus / Pro 100 / Pro 200 |
| **OpenAI** | `GPT-6.2 Astra` *(+ GPT-6 Astra)* | 1.0× *(not included)* | **17.6×** (`$1.8K`) | **17.7×** (`$3.5K`) | Pro 100 / Pro 200 |

> **Scope note:** Effective subscription cost reflects full monthly cap utilization under SemiAnalysis's workload mix; lighter usage scales effective cost proportionally. Plans not including `Fable 5.2` or `Astra` at `$20/mo` fall back to `1.0×` pay-as-you-go API pricing.

---

## Tier Sensitivity: `$20/mo` vs. `$100/mo` vs. `$200/mo`

![Subscription Tier Sensitivity (1200+ Elo): Top 10 Models across $20, $100, and $200 tiers](outputs/subscription_tier_comparison.png)

| Tier | Mean MI $\text{AIC}_c$ Weights (RMSE) | Key Takeaway | #1 Model vs. Tier Frontier | Frontier Runners-Up |
| --- | --- | --- | --- | --- |
| **`$20/mo`** | **Semi-Log `91.5%`** / Box-Cox `4.3%` / Shifted Log `4.3%` (`26.4` Elo) | `Claude Opus 5.5` (`58.9×`) and `Gemini 4 Neon` (`26.1×`) dominate while `Astra` and `Fable 5.2` are excluded from `$20` plans | **`Claude Opus 5.5 (xhigh)`** (`+42.9 ± 22.5`) | `Opus 5.5 (max)` (`+37.0 ± 11.2`), `Gemini 4 Neon (high)` (`+7.4 ± 18.7`) |
| **`$100/mo`** | **Semi-Log `99.0%`** / Shifted Log `0.5%` / Box-Cox `0.4%` (`21.1` Elo) | `GPT-6.3 Astra` (`52.8×`) sweeps `#1–#4` (`high` `+18.5` through `max` `+3.4`), followed closely by `Claude Fable 5.2` (`high` `-10.7`, `medium` `-18.9`) | **`GPT-6.3 Astra (high)`** (`+18.5 ± 15.6`) | `GPT-6.3 Astra (xhigh)` (`+15.1 ± 16.0`), `GPT-6.3 Astra (medium)` (`+14.2 ± 14.1`) |
| **`$200/mo`** | **Semi-Log `98.1%`** / Shifted Log `1.0%` / Box-Cox `0.9%` (`23.1` Elo) | `GPT-6.3 Astra` (`53.1×`) sweeps `#1–#4` (`+5.4` to `+22.1`), followed by `Claude Fable 5.2` (`high` `-11.5`, `medium` `-18.3`) | **`GPT-6.3 Astra (high)`** (`+22.1 ± 17.7`) | `GPT-6.3 Astra (medium)` (`+18.8 ± 16.9`), `GPT-6.3 Astra (xhigh)` (`+18.3 ± 17.3`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 17 | -101.4 | **-93.6** | -92.3 | -10.7 |
| **OpenAI** | 18 | -104.0 | **-105.0** | -137.6 | +18.5 |
| **Google** | 11 | -91.4 | **-109.9** | -109.0 | -66.3 |

---

## Full Subscription-Adjusted Ranking (All 46 Configurations ≥1200 Elo, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 3-provider API Rubin MI ranking to the `$100/mo` subscription Rubin MI ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 46 frontier-class (1200+ Elo) configurations ranked relative to the Rubin MI Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | +2 | **GPT-6.3 Astra** | high | $1.41 | 52.8x | $0.0267 | 1368.9 | 1350.7 | **+18.5** | [-13.7, +49.9] | 80.9% | Extrap |
| 2 | +4 | **GPT-6.3 Astra** | xhigh | $1.92 | 52.8x | $0.0364 | 1374.3 | 1359.8 | **+15.1** | [-16.5, +45.2] | 59.8% | Extrap |
| 3 | -2 | **GPT-6.3 Astra** | medium | $0.78 | 52.8x | $0.0147 | 1347.5 | 1333.0 | **+14.2** | [-12.1, +42.7] | 99.8% | Extrap |
| 4 | +5 | **GPT-6.3 Astra** | max | $4.00 | 52.8x | $0.0758 | 1385 | 1381.6 | **+3.4** | [-23.7, +25.4] | 57.2% | Obs |
| 5 | 0 | **Claude Fable 5.2** | high | $4.14 | 12.3x | $0.3368 | 1414.9 | 1426.1 | **-10.7** | [-46.8, +10.8] | 77.6% | Extrap |
| 6 | -4 | **Claude Fable 5.2** | medium | $1.88 | 12.3x | $0.1525 | 1382.8 | 1402.6 | **-18.9** | [-65.2, +14.7] | 33.2% | Extrap |
| 7 | +1 | **Claude Fable 5.2** | xhigh | $6.47 | 12.3x | $0.5263 | 1414.9 | 1439.5 | **-22.5** | [-67.5, +5.9] | 48.7% | Extrap |
| 8 | -4 | **Claude Fable 5.2** | low | $1.56 | 12.3x | $0.1267 | 1372.1 | 1397.1 | **-23.9** | [-70.0, +13.8] | 22.7% | Extrap |
| 9 | +1 | **Claude Fable 5.2** | max | $10.99 | 12.3x | $0.8935 | 1431 | 1455.2 | **-24.2** | [-73.3, +3.0] | 63.3% | Obs |
| 10 | +8 | **GPT-6.3 Astra** | persistent | $10.94 | 52.8x | $0.2072 | 1379.6 | 1411.2 | **-31.3** | [-80.1, +6.1] | 22.0% | Extrap |
| 11 | +2 | **Claude Opus 5.5** | xhigh | $4.47 | 57.3x | $0.0781 | 1349.9 | 1382.3 | **-32.0** | [-78.1, +10.2] | 6.8% | Interp |
| 12 | -5 | **GPT-6.3 Astra** | low | $0.33 | 52.8x | $0.0062 | 1272.5 | 1306.9 | **-33.7** | [-60.1, -5.3] | 100.0% | Extrap |
| 13 | +6 | **Claude Opus 5.5** | max | $7.93 | 57.3x | $0.1384 | 1361 | 1399.6 | **-38.6** | [-68.7, -18.8] | 0.0% | Obs |
| 14 | -2 | **Gemini 4 Neon** | high | $1.56 | 26.1x | $0.0598 | 1307.3 | 1374.4 | **-66.3** | [-118.8, -17.4] | 0.2% | Extrap |
| 15 | -1 | **Gemini 4 Neon** | xhigh | $2.56 | 26.1x | $0.0981 | 1318 | 1389.3 | **-71.3** | [-99.8, -50.9] | 0.0% | Obs |
| 16 | -5 | **Gemini 4 Neon** | medium | $0.84 | 26.1x | $0.0323 | 1280.5 | 1356.1 | **-74.6** | [-124.7, -22.9] | 0.3% | Extrap |
| 17 | +7 | **Claude Opus 5.5** | high | $2.38 | 57.3x | $0.0415 | 1283 | 1363.6 | **-80.6** | [-107.3, -54.0] | 0.0% | Obs |
| 18 | +9 | **Claude Opus 5.5** | medium | $1.74 | 57.3x | $0.0303 | 1261.6 | 1354.3 | **-92.3** | [-141.6, -40.0] | 0.2% | Extrap |
| 19 | +2 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 26.1x | $0.0582 | 1266 | 1373.7 | **-107.7** | [-133.8, -83.3] | 0.0% | Obs |
| 20 | -5 | **Gemini 4 Carbon** | high | $2.23 | 8.7x | $0.2563 | 1309 | 1417.9 | **-108.9** | [-142.9, -88.6] | 0.0% | Obs |
| 21 | -1 | **Gemini 4 Hydrogen** | high | $0.94 | 26.1x | $0.0361 | 1249.9 | 1359.5 | **-109.0** | [-164.8, -53.9] | 0.1% | Extrap |
| 22 | -6 | **Gemini 4 Neon** | low | $0.42 | 26.1x | $0.0160 | 1221.5 | 1335.4 | **-113.5** | [-167.7, -57.0] | 1.7% | Extrap |
| 23 | -6 | **Gemini 4 Carbon** | medium | $1.92 | 8.7x | $0.2209 | 1298.3 | 1413.6 | **-115.5** | [-167.3, -65.7] | 0.0% | Extrap |
| 24 | +6 | **Claude Sonnet 5.5** | xhigh | $2.24 | 42.1x | $0.0533 | 1253.1 | 1371.0 | **-117.2** | [-163.9, -70.7] | 0.0% | Interp |
| 25 | +7 | **Claude Sonnet 5.5** | max | $4.91 | 42.1x | $0.1166 | 1276 | 1394.4 | **-118.4** | [-147.6, -98.6] | 0.0% | Obs |
| 26 | -3 | **GPT-6.1 Terra** | max | $0.97 | 21.8x | $0.0445 | 1237 | 1365.7 | **-128.7** | [-154.9, -102.2] | 0.0% | Obs |
| 27 | +1 | **GPT-6.1 Sol** | max | $1.16 | 21.8x | $0.0532 | 1236 | 1371.0 | **-135.0** | [-160.7, -109.8] | 0.0% | Obs |
| 28 | +3 | **Claude Sonnet 5.5** | high | $1.01 | 42.1x | $0.0240 | 1212 | 1347.3 | **-135.3** | [-165.7, -104.4] | 0.0% | Obs |
| 29 | -3 | **GPT-6.1 Sol** | xhigh | $0.80 | 21.8x | $0.0365 | 1223.3 | 1359.6 | **-135.9** | [-184.2, -90.3] | 0.0% | Interp |
| 30 | -8 | **Gemini 4 Carbon** | low | $2.08 | 8.7x | $0.2391 | 1276.8 | 1416.1 | **-138.9** | [-197.3, -89.8] | 0.0% | Extrap |
| 31 | -6 | **GPT-6.1 Sol** | high | $0.66 | 21.8x | $0.0303 | 1214.9 | 1354.0 | **-139.3** | [-183.4, -89.0] | 0.1% | Interp |
| 32 | -3 | **Gemini 4 Argon** | high | $1.23 | 26.1x | $0.0471 | 1227 | 1367.4 | **-140.4** | [-166.1, -114.2] | 0.0% | Obs |
| 33 | +1 | **GPT-6 Astra** | high | $3.77 | 17.6x | $0.2141 | 1259.3 | 1412.6 | **-153.6** | [-205.4, -103.2] | 0.0% | Extrap |
| 34 | +2 | **GPT-6 Astra** | xhigh | $4.21 | 17.6x | $0.2392 | 1259.3 | 1416.0 | **-155.9** | [-210.8, -105.0] | 0.0% | Extrap |
| 35 | +8 | **GPT-6 Astra** | max | $6.84 | 17.6x | $0.3886 | 1270 | 1430.4 | **-160.4** | [-200.0, -137.8] | 0.0% | Obs |
| 36 | +4 | **Claude Fable 5.1** | xhigh | $7.75 | 12.3x | $0.6302 | 1283.4 | 1445.0 | **-161.1** | [-224.0, -110.3] | 0.0% | Extrap |
| 37 | -4 | **Gemini 4 Argon** | medium | $1.48 | 26.1x | $0.0566 | 1210.9 | 1372.7 | **-162.3** | [-216.1, -112.0] | 0.0% | Extrap |
| 38 | 0 | **GPT-6 Astra** | medium | $3.22 | 17.6x | $0.1832 | 1243.2 | 1407.8 | **-164.2** | [-212.3, -112.5] | 0.0% | Extrap |
| 39 | -4 | **GPT-6.2 Astra** | xhigh | $2.36 | 17.6x | $0.1344 | 1231.0 | 1398.7 | **-167.9** | [-218.8, -117.0] | 0.0% | Extrap |
| 40 | +1 | **Claude Fable 5.1** | high | $5.57 | 12.3x | $0.4526 | 1267.3 | 1435.3 | **-168.2** | [-225.2, -120.6] | 0.0% | Extrap |
| 41 | +4 | **Claude Fable 5.1** | max | $9.13 | 12.3x | $0.7423 | 1278 | 1449.7 | **-171.7** | [-219.7, -145.5] | 0.0% | Obs |
| 42 | -5 | **GPT-6.2 Astra** | high | $1.98 | 17.6x | $0.1124 | 1220.3 | 1393.8 | **-173.6** | [-224.3, -125.1] | 0.0% | Extrap |
| 43 | +1 | **GPT-6.2 Astra** | max | $3.60 | 17.6x | $0.2045 | 1231 | 1411.2 | **-180.2** | [-212.2, -160.5] | 0.0% | Obs |
| 44 | -2 | **Claude Fable 5.1** | medium | $4.22 | 12.3x | $0.3431 | 1245.8 | 1426.9 | **-180.5** | [-238.6, -132.8] | 0.0% | Extrap |
| 45 | -6 | **GPT-6.2 Astra** | medium | $1.58 | 17.6x | $0.0899 | 1204.2 | 1386.9 | **-182.1** | [-233.5, -134.5] | 0.0% | Extrap |
| 46 | 0 | **Claude Fable 5.1** | low | $3.46 | 12.3x | $0.2813 | 1224.4 | 1421.0 | **-195.2** | [-254.6, -144.0] | 0.0% | Extrap |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API MI workbook, Subscription MI workbook, all charts & docs/index.html
```
