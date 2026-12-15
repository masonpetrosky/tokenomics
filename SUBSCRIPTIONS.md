# Subscription-Adjusted Tokenomics (≥20% Win Rate Cohort): Per-Model Value Under SemiAnalysis Subsidies

A companion analysis to the [API-cost study](README.md) evaluating all **31 active frontier-class Anthropic, Google, and OpenAI model/effort configurations** meeting the dynamic **≥20% implied Elo win-rate threshold vs. the current #1 model** ($S \ge 1431 - 400\log_{10}(4) = 1190.2$ Elo, excluding superseded older generations `Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra`, and `GPT-6.2 Astra`; retaining `GPT-6.1 Sol` because it outscores `GPT-6.2 Sol`) under **SemiAnalysis's measured monthly API-value-to-price subsidy multiples** (*"Every Plan, Every Model"*, plus `GPT-6.3 Astra` at `3×` the `GPT-6.2 Astra` OpenAI subsidy) using full floating-point costs, pure **AA-Briefcase `Analytical_Quality_Elo`** Elo-to-Elo imputation, shared **$M = 1{,}000$ Student-$t$ Rubin Multiple Imputation draws**, and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, inspect 95% MI CIs & `P(Pareto)`, switch Score Imputers or Effort-Scaling Slope ($\beta$), or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost (≥1190 Elo / ≥20% Win Rate)](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the **`$100/month` power-user tier** (`Claude Max $100`, `Google AI Ultra 5x $100`, `ChatGPT Pro 100 $100`) and defining each model's **Effective Subscription Cost** (representing the 100% monthly cap-utilization lower bound) as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{Subscription Subsidy Multiple}}$$

each subscription tier is evaluated across the **exact same $M = 1{,}000$ correlated Student-$t$ Rubin MI draws** as [`analyze.py`](analyze.py) on the dynamic **≥20% win-rate cohort** (≥1190.2 Elo today).

On the `$100/mo` tier (averaging **5.9 Pareto configs** per draw, **7** on point estimates; mean frontier $\text{RMSE} = 23.0$ Elo, point $\text{RMSE} = 14.7$ Elo, $R^2 = 0.8488$), **Semi-Log** ($1431.4 + 24.0\ln C$) carries **`99.6%`** mean MI Akaike weight (`Box-Cox` `0.2%`, `Shifted Log` `0.2%`).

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
| **`$20/mo`** | **Semi-Log `95.6%`** / Box-Cox `2.2%` / Shifted Log `2.2%` (`39.9` Elo) | `GPT-6.3 Astra` (`22.5×` via Plus Work/Codex) sweeps `#1–#3` (`xhigh` `+44.1`, `max` `+36.1`, `high` `+33.4`), ahead of `Claude Opus 5.5` (`58.9×`), while `Claude Fable 5.2` remains excluded (`1.0×`) | **`GPT-6.3 Astra (xhigh)`** (`+44.1 ± 23.5`) | `GPT-6.3 Astra (max)` (`+36.1 ± 23.0`), `GPT-6.3 Astra (high)` (`+33.4 ± 23.2`) |
| **`$100/mo`** | **Semi-Log `99.6%`** / Box-Cox `0.2%` / Shifted Log `0.2%` (`23.0` Elo) | `GPT-6.3 Astra` (`52.8×`) sweeps `#1–#5` (`xhigh` `+21.8`, `max` `+12.2`, `high` `+11.8`, `persistent` `-17.5`, `medium` `-19.3`), followed closely by `Claude Fable 5.2 (max)` (`-19.5`) | **`GPT-6.3 Astra (xhigh)`** (`+21.8 ± 21.7`) | `GPT-6.3 Astra (max)` (`+12.2 ± 21.3`), `GPT-6.3 Astra (high)` (`+11.8 ± 21.3`) |
| **`$200/mo`** | **Semi-Log `99.1%`** / Box-Cox `0.5%` / Shifted Log `0.5%` (`27.0` Elo) | `GPT-6.3 Astra` (`53.1×`) sweeps `#1–#5` (`xhigh` `+27.8`, `high` `+18.9`, `max` `+15.9`, `medium` `-10.3`, `persistent` `-17.3`) | **`GPT-6.3 Astra (xhigh)`** (`+27.8 ± 22.8`) | `GPT-6.3 Astra (high)` (`+18.9 ± 22.9`), `GPT-6.3 Astra (max)` (`+15.9 ± 22.3`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 12 | -59.3 | **-60.6** | -38.3 | -19.5 |
| **OpenAI** | 11 | -31.8 | **-68.0** | -119.1 | +21.8 |
| **Google** | 8 | -55.7 | **-101.3** | -105.0 | -63.0 |

---

## Full Subscription-Adjusted Ranking (All 31 Active Configurations ≥1190.2 Elo, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 3-provider API Rubin MI ranking to the `$100/mo` subscription Rubin MI ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 31 active frontier-class (≥20% win rate / ≥1190.2 Elo) configurations ranked relative to the Rubin MI Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | +1 | **GPT-6.3 Astra** | xhigh | $1.92 | 52.8x | $0.0364 | 1370.1 | 1350.7 | **+21.8** | [-15.6, +67.3] | 78.5% | Extrap |
| 2 | +4 | **GPT-6.3 Astra** | max | $4.00 | 52.8x | $0.0758 | 1385 | 1372.8 | **+12.2** | [-30.4, +50.1] | 66.1% | Obs |
| 3 | -2 | **GPT-6.3 Astra** | high | $1.41 | 52.8x | $0.0267 | 1352.0 | 1340.8 | **+11.8** | [-25.7, +62.3] | 91.9% | Extrap |
| 4 | +22 | **GPT-6.3 Astra** | persistent | $10.94 | 52.8x | $0.2072 | 1386.5 | 1404.6 | **-17.5** | [-78.5, +18.5] | 40.2% | Extrap |
| 5 | -1 | **GPT-6.3 Astra** | medium | $0.78 | 52.8x | $0.0147 | 1303.6 | 1322.5 | **-19.3** | [-54.7, +30.8] | 99.5% | Extrap |
| 6 | +4 | **Claude Fable 5.2** | max | $10.99 | 12.3x | $0.8935 | 1431 | 1450.5 | **-19.5** | [-95.0, +8.3] | 78.6% | Obs |
| 7 | +1 | **Claude Fable 5.2** | xhigh | $6.47 | 12.3x | $0.5263 | 1405.4 | 1433.3 | **-27.5** | [-90.6, +7.1] | 53.1% | Extrap |
| 8 | -5 | **Claude Fable 5.2** | medium | $1.88 | 12.3x | $0.1525 | 1367.1 | 1394.6 | **-28.3** | [-93.9, +21.1] | 18.3% | Extrap |
| 9 | +20 | **Claude Opus 5.5** | max | $7.93 | 57.3x | $0.1384 | 1361 | 1391.8 | **-30.8** | [-76.5, -2.2] | 0.0% | Obs |
| 10 | +12 | **Claude Opus 5.5** | xhigh | $4.47 | 57.3x | $0.0781 | 1339.4 | 1373.8 | **-33.6** | [-94.8, +22.5] | 5.7% | Interp |
| 11 | -4 | **Claude Fable 5.2** | high | $4.14 | 12.3x | $0.3368 | 1382.6 | 1419.5 | **-38.1** | [-98.6, +6.2] | 24.5% | Extrap |
| 12 | -7 | **Claude Fable 5.2** | low | $1.56 | 12.3x | $0.1267 | 1350.5 | 1389.0 | **-38.4** | [-106.6, +14.8] | 9.2% | Extrap |
| 13 | +2 | **Gemini 4 Neon** | xhigh | $2.56 | 26.1x | $0.0981 | 1318 | 1381.0 | **-63.0** | [-106.6, -29.2] | 0.0% | Obs |
| 14 | +11 | **Claude Opus 5.5** | high | $2.38 | 57.3x | $0.0415 | 1283 | 1353.9 | **-70.9** | [-119.1, -21.3] | 0.7% | Obs |
| 15 | -3 | **Gemini 4 Neon** | high | $1.56 | 26.1x | $0.0598 | 1286.5 | 1365.6 | **-78.9** | [-135.7, -20.9] | 0.2% | Extrap |
| 16 | +12 | **Claude Opus 5.5** | medium | $1.74 | 57.3x | $0.0303 | 1252.1 | 1344.1 | **-93.0** | [-161.5, -22.1] | 2.9% | Extrap |
| 17 | +3 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 26.1x | $0.0582 | 1266 | 1364.6 | **-98.6** | [-143.4, -56.4] | 0.0% | Obs |
| 18 | -4 | **Gemini 4 Carbon** | high | $2.23 | 8.7x | $0.2563 | 1309 | 1411.2 | **-102.2** | [-152.5, -80.4] | 0.0% | Obs |
| 19 | -6 | **Gemini 4 Carbon** | medium | $1.92 | 8.7x | $0.2209 | 1298.0 | 1406.5 | **-107.8** | [-174.7, -49.8] | 0.0% | Extrap |
| 20 | +11 | **Claude Sonnet 5.5** | max | $4.91 | 42.1x | $0.1166 | 1276 | 1386.4 | **-110.4** | [-154.7, -78.7] | 0.0% | Obs |
| 21 | +9 | **Claude Sonnet 5.5** | xhigh | $2.24 | 42.1x | $0.0533 | 1249.9 | 1361.9 | **-111.4** | [-176.1, -53.9] | 0.0% | Interp |
| 22 | -6 | **Gemini 4 Neon** | medium | $0.84 | 26.1x | $0.0323 | 1235.1 | 1346.4 | **-111.7** | [-173.0, -37.5] | 0.5% | Extrap |
| 23 | -4 | **GPT-6.1 Terra** | max | $0.97 | 21.8x | $0.0445 | 1237 | 1356.1 | **-119.1** | [-166.5, -70.7] | 0.0% | Obs |
| 24 | -3 | **Gemini 4 Hydrogen** | high | $0.94 | 26.1x | $0.0361 | 1228.0 | 1349.6 | **-122.1** | [-185.7, -56.1] | 0.8% | Extrap |
| 25 | -16 | **GPT-6.1 Terra** | xhigh | $0.43 | 21.8x | $0.0195 | 1205.7 | 1330.0 | **-123.9** | [-194.0, -49.4] | 15.9% | Interp |
| 26 | +1 | **Claude Sonnet 5.5** | high | $1.01 | 42.1x | $0.0240 | 1212 | 1336.6 | **-124.6** | [-178.1, -63.3] | 1.2% | Obs |
| 27 | -9 | **GPT-6.1 Sol** | xhigh | $0.80 | 21.8x | $0.0365 | 1224.3 | 1349.9 | **-125.6** | [-187.7, -57.2] | 0.2% | Interp |
| 28 | -4 | **GPT-6.1 Sol** | max | $1.16 | 21.8x | $0.0532 | 1236 | 1361.7 | **-125.7** | [-169.9, -81.2] | 0.0% | Obs |
| 29 | -6 | **Gemini 4 Carbon** | low | $2.08 | 8.7x | $0.2391 | 1281.4 | 1408.8 | **-126.5** | [-193.1, -69.3] | 0.0% | Extrap |
| 30 | -13 | **GPT-6.1 Sol** | high | $0.66 | 21.8x | $0.0303 | 1217.3 | 1344.3 | **-127.4** | [-194.4, -58.4] | 0.5% | Interp |
| 31 | -20 | **GPT-6.1 Sol** | medium | $0.46 | 21.8x | $0.0211 | 1198 | 1332.6 | **-134.6** | [-189.2, -70.3] | 3.6% | Obs |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API MI workbook, Subscription MI workbook, all charts & docs/index.html
```
