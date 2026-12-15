# Subscription-Adjusted Tokenomics (≥20% Win Rate Cohort): Per-Model Value Under SemiAnalysis Subsidies

A companion analysis to the [API-cost study](README.md) evaluating all **31 active frontier-class Anthropic, Google, and OpenAI model/effort configurations** meeting the dynamic **≥20% implied Elo win-rate threshold vs. the current #1 model** ($S \ge 1431 - 400\log_{10}(4) = 1190.2$ Elo, excluding superseded older generations `Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra`, and `GPT-6.2 Astra`; retaining `GPT-6.1 Sol` because it outscores `GPT-6.2 Sol`) under **SemiAnalysis's measured monthly API-value-to-price subsidy multiples** (*"Every Plan, Every Model"*, plus `GPT-6.3 Astra` at `3×` the `GPT-6.2 Astra` OpenAI subsidy) using full floating-point costs, **50/50 AA-Briefcase `Analytical_Quality_Elo` + `Presentation_Elo`** Elo-to-Elo imputation, shared **$M = 1{,}000$ Student-$t$ Rubin Multiple Imputation draws**, and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, inspect 95% MI CIs & `P(Pareto)`, switch Score Imputers or Effort-Scaling Slope ($\beta$), or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost (≥1190 Elo / ≥20% Win Rate)](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the **`$100/month` power-user tier** (`Claude Max $100`, `Google AI Ultra 5x $100`, `ChatGPT Pro 100 $100`) and defining each model's **Effective Subscription Cost** (representing the 100% monthly cap-utilization lower bound) as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{Subscription Subsidy Multiple}}$$

each subscription tier is evaluated across the **exact same $M = 1{,}000$ correlated Student-$t$ Rubin MI draws** as [`analyze.py`](analyze.py) on the dynamic **≥20% win-rate cohort** (≥1190.2 Elo today).

On the `$100/mo` tier (averaging **6.2 Pareto configs** per draw, **7** on point estimates; mean frontier $\text{RMSE} = 23.5$ Elo, point $\text{RMSE} = 16.2$ Elo, $R^2 = 0.8448$), **Semi-Log** ($1432.2 + 25.3\ln C$) carries **`99.4%`** mean MI Akaike weight (`Box-Cox` `0.3%`, `Shifted Log` `0.3%`).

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
| **OpenAI** | `GPT-6.3 Astra` | **22.5×** (`$450`)* | **52.8×** (`$5.3K`) | **53.1×** (`$10.6K`) | `3× GPT-6.2 Astra` (Plus Work/Codex / Pro 100 / Pro 200) |
| **OpenAI** | `GPT-6.1 Sol` & `GPT-6.1 Terra` | **9.3×** (`$186`) | **21.8×** (`$2.2K`) | **22.4×** (`$4.5K`) | Plus / Pro 100 / Pro 200 |

> **Scope note:** Effective subscription cost reflects full monthly cap utilization under SemiAnalysis's workload mix; lighter usage scales effective cost proportionally. `Claude Fable 5.2` is excluded from `$20/mo` Claude Pro and falls back to `1.0×` pay-as-you-go API pricing. \*Because SemiAnalysis did not publish a `$20/mo` ChatGPT Plus figure for Astra (which is available on Plus in Work/Codex rather than standard chat), `$20/mo` Astra is scaled from Pro 100 using SemiAnalysis's measured `GPT-6.2 Sol` Plus-to-Pro-100 ratio (`9.3 / 21.8 = 42.7%` → `7.5×` for `GPT-6.2 Astra`, and `3×` = `22.5×` for `GPT-6.3 Astra`).

---

## Tier Sensitivity: `$20/mo` vs. `$100/mo` vs. `$200/mo`

![Subscription Tier Sensitivity (≥1190 Elo): Top 10 Models across $20, $100, and $200 tiers](outputs/subscription_tier_comparison.png)

| Tier | Mean MI $\text{AIC}_c$ Weights (RMSE) | Key Takeaway | #1 Model vs. Tier Frontier | Frontier Runners-Up |
| --- | --- | --- | --- | --- |
| **`$20/mo`** | **Semi-Log `94.6%`** / Box-Cox `2.7%` / Shifted Log `2.7%` (`37.1` Elo) | `GPT-6.3 Astra` (`22.5×` via Plus Work/Codex) sweeps `#1–#3` (`xhigh` `+42.9`, `max` `+37.0`, `high` `+29.1`), ahead of `Claude Opus 5.5` (`58.9×`), while `Claude Fable 5.2` remains excluded (`1.0×`) | **`GPT-6.3 Astra (xhigh)`** (`+42.9 ± 23.2`) | `GPT-6.3 Astra (max)` (`+37.0 ± 19.2`), `GPT-6.3 Astra (high)` (`+29.1 ± 22.6`) |
| **`$100/mo`** | **Semi-Log `99.4%`** / Box-Cox `0.3%` / Shifted Log `0.3%` (`23.5` Elo) | `GPT-6.3 Astra` (`52.8×`) sweeps `#1–#5` (`xhigh` `+24.1`, `max` `+14.9`, `high` `+12.0`, `persistent` `-18.9`, `medium` `-21.0`), followed closely by `Claude Fable 5.2 (max/medium/xhigh)` (`-21.3` to `-22.9`) | **`GPT-6.3 Astra (xhigh)`** (`+24.1 ± 21.7`) | `GPT-6.3 Astra (max)` (`+14.9 ± 20.2`), `GPT-6.3 Astra (high)` (`+12.0 ± 20.9`) |
| **`$200/mo`** | **Semi-Log `98.7%`** / Box-Cox `0.6%` / Shifted Log `0.6%` (`24.5` Elo) | `GPT-6.3 Astra` (`53.1×`) sweeps `#1–#5` (`xhigh` `+27.1`, `max` `+16.6`, `high` `+15.5`, `medium` `-16.5`, `persistent` `-18.7`) | **`GPT-6.3 Astra (xhigh)`** (`+27.1 ± 21.7`) | `GPT-6.3 Astra (max)` (`+16.6 ± 19.5`), `GPT-6.3 Astra (high)` (`+15.5 ± 20.7`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 12 | -59.8 | **-56.5** | -34.6 | -21.3 |
| **OpenAI** | 11 | -33.3 | **-65.1** | -115.4 | +24.1 |
| **Google** | 8 | -48.2 | **-90.4** | -98.6 | -60.7 |

---

## Full Subscription-Adjusted Ranking (All 31 Active Configurations ≥1190.2 Elo, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 3-provider API Rubin MI ranking to the `$100/mo` subscription Rubin MI ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 31 active frontier-class (≥20% win rate / ≥1190.2 Elo) configurations ranked relative to the Rubin MI Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | +3 | **GPT-6.3 Astra** | xhigh | $1.92 | 52.8x | $0.0364 | 1368.6 | 1346.7 | **+24.1** | [-13.4, +70.4] | 81.8% | Extrap |
| 2 | +5 | **GPT-6.3 Astra** | max | $4.00 | 52.8x | $0.0758 | 1385 | 1370.1 | **+14.9** | [-24.3, +52.5] | 69.0% | Obs |
| 3 | 0 | **GPT-6.3 Astra** | high | $1.41 | 52.8x | $0.0267 | 1347.7 | 1336.2 | **+12.0** | [-25.1, +61.4] | 92.0% | Extrap |
| 4 | +25 | **GPT-6.3 Astra** | persistent | $10.94 | 52.8x | $0.2072 | 1384.4 | 1403.8 | **-18.9** | [-79.5, +18.2] | 38.1% | Extrap |
| 5 | 0 | **GPT-6.3 Astra** | medium | $0.78 | 52.8x | $0.0147 | 1296.4 | 1316.9 | **-21.0** | [-53.5, +27.7] | 99.4% | Extrap |
| 6 | +8 | **Claude Fable 5.2** | max | $10.99 | 12.3x | $0.8935 | 1431 | 1452.3 | **-21.3** | [-93.4, +6.5] | 74.0% | Obs |
| 7 | -6 | **Claude Fable 5.2** | medium | $1.88 | 12.3x | $0.1525 | 1371.0 | 1393.1 | **-22.8** | [-86.1, +22.3] | 21.6% | Extrap |
| 8 | +1 | **Claude Fable 5.2** | xhigh | $6.47 | 12.3x | $0.5263 | 1410.7 | 1434.1 | **-22.9** | [-79.2, +10.0] | 59.1% | Extrap |
| 9 | -3 | **Claude Fable 5.2** | high | $4.14 | 12.3x | $0.3368 | 1391.9 | 1419.4 | **-28.7** | [-83.6, +8.2] | 37.0% | Extrap |
| 10 | +18 | **Claude Opus 5.5** | max | $7.93 | 57.3x | $0.1384 | 1361 | 1390.2 | **-29.2** | [-71.0, -0.3] | 0.0% | Obs |
| 11 | -9 | **Claude Fable 5.2** | low | $1.56 | 12.3x | $0.1267 | 1356.0 | 1387.2 | **-31.1** | [-91.7, +17.4] | 11.9% | Extrap |
| 12 | +12 | **Claude Opus 5.5** | xhigh | $4.47 | 57.3x | $0.0781 | 1332.4 | 1371.1 | **-38.1** | [-95.6, +17.2] | 4.2% | Interp |
| 13 | +4 | **Gemini 4 Neon** | xhigh | $2.56 | 26.1x | $0.0981 | 1318 | 1378.7 | **-60.7** | [-100.6, -27.0] | 0.0% | Obs |
| 14 | -3 | **Gemini 4 Neon** | high | $1.56 | 26.1x | $0.0598 | 1299.9 | 1362.5 | **-62.2** | [-116.5, -0.5] | 1.1% | Extrap |
| 15 | +10 | **Claude Opus 5.5** | high | $2.38 | 57.3x | $0.0415 | 1283 | 1350.1 | **-67.1** | [-113.5, -19.0] | 0.7% | Obs |
| 16 | -8 | **Gemini 4 Neon** | medium | $0.84 | 26.1x | $0.0323 | 1261.5 | 1342.1 | **-80.8** | [-137.0, -14.4] | 3.7% | Extrap |
| 17 | +9 | **Claude Opus 5.5** | medium | $1.74 | 57.3x | $0.0303 | 1258.4 | 1339.6 | **-82.1** | [-151.4, -12.7] | 5.4% | Extrap |
| 18 | +4 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 26.1x | $0.0582 | 1266 | 1361.4 | **-95.4** | [-138.1, -53.4] | 0.0% | Obs |
| 19 | -3 | **Gemini 4 Carbon** | high | $2.23 | 8.7x | $0.2563 | 1309 | 1410.7 | **-101.7** | [-149.2, -79.8] | 0.0% | Obs |
| 20 | -7 | **Gemini 4 Carbon** | medium | $1.92 | 8.7x | $0.2209 | 1301.3 | 1405.7 | **-103.7** | [-165.2, -47.0] | 0.0% | Extrap |
| 21 | -3 | **Gemini 4 Hydrogen** | high | $0.94 | 26.1x | $0.0361 | 1241.9 | 1345.6 | **-104.1** | [-165.9, -36.0] | 1.3% | Extrap |
| 22 | +8 | **Claude Sonnet 5.5** | xhigh | $2.24 | 42.1x | $0.0533 | 1251.9 | 1358.6 | **-106.1** | [-169.7, -49.4] | 0.0% | Interp |
| 23 | +8 | **Claude Sonnet 5.5** | max | $4.91 | 42.1x | $0.1166 | 1276 | 1384.5 | **-108.5** | [-149.5, -77.2] | 0.0% | Obs |
| 24 | -3 | **Gemini 4 Carbon** | low | $2.08 | 8.7x | $0.2391 | 1292.3 | 1408.2 | **-114.9** | [-180.0, -60.3] | 0.0% | Extrap |
| 25 | -5 | **GPT-6.1 Terra** | max | $0.97 | 21.8x | $0.0445 | 1237 | 1352.4 | **-115.4** | [-160.5, -68.7] | 0.0% | Obs |
| 26 | -7 | **GPT-6.1 Sol** | xhigh | $0.80 | 21.8x | $0.0365 | 1227.6 | 1345.8 | **-118.1** | [-182.7, -49.9] | 0.2% | Interp |
| 27 | 0 | **Claude Sonnet 5.5** | high | $1.01 | 42.1x | $0.0240 | 1212 | 1331.8 | **-119.8** | [-172.5, -59.7] | 1.8% | Obs |
| 28 | -13 | **GPT-6.1 Sol** | high | $0.66 | 21.8x | $0.0303 | 1219.6 | 1340.0 | **-120.6** | [-187.0, -51.5] | 0.8% | Interp |
| 29 | -19 | **GPT-6.1 Terra** | xhigh | $0.43 | 21.8x | $0.0195 | 1203.5 | 1324.8 | **-121.0** | [-191.1, -47.3] | 16.2% | Interp |
| 30 | -7 | **GPT-6.1 Sol** | max | $1.16 | 21.8x | $0.0532 | 1236 | 1358.4 | **-122.4** | [-166.0, -78.9] | 0.0% | Obs |
| 31 | -19 | **GPT-6.1 Sol** | medium | $0.46 | 21.8x | $0.0211 | 1198 | 1327.6 | **-129.6** | [-183.5, -66.3] | 3.7% | Obs |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API MI workbook, Subscription MI workbook, all charts & docs/index.html
```
