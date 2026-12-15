# Subscription-Adjusted Tokenomics (≥20% Win Rate Cohort): Per-Model Value Under SemiAnalysis Subsidies

The **[December 15, 2026 Agent Arena Index](https://arena.ai/leaderboard/agent)** puts Claude Fable 5.2 (max) first at **1,433**. All **32 active configurations** in the [API analysis](README.md) are from Anthropic, Google or OpenAI and qualify for this comparison at the **1,192.2 Elo** cutoff. Arena measures 13 directly. The other 19 use estimates from the same 50/50 AA-Briefcase model as the API analysis.

**Claude Opus 5.5 (max)** leads at `$20/month`. **GPT-6.3 Astra (xhigh)** leads at `$100` and `$200` under the existing assumption that its subsidy is three times GPT-6.2 Astra’s. With [medium now measured](https://arena.ai/leaderboard/agent/models/gpt-6.3-astra-medium-vw98), the estimates for high and xhigh interpolate between medium and max. At `$200`, xhigh leads Gemini 4 Neon (high) by 2.5 Elo, well within the uncertainty of both estimates.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, inspect 95% MI CIs & `P(Pareto)`, switch Score Imputers or Effort-Scaling Slope ($\beta$), or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost (≥1192.2 Elo / ≥20% Win Rate)](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Effective cost per task assumes full use of the monthly cap at the workload mix used by SemiAnalysis. The calculation divides the API cost per Arena task by the model’s subsidy multiple for the selected tier.

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{Subscription Subsidy Multiple}}$$

The three tiers share the [API analysis](README.md) cohort and 1,000 correlated Student-$t$ imputation draws. Each tier gets its own Akaike-weighted frontier. The subscription multipliers have not changed.

At **`$100/month`**, GPT-6.3 Astra (medium) moves from eighth to fifth, the highest rank among measured configurations. Its `$0.80` median API cost translates to an estimated `$0.0152` per task at full utilization. It makes the Pareto frontier in 98.1% of draws. The interpolated xhigh and high settings rank first and second.

The `$100/month` point-estimate Pareto frontier includes 10 configurations. The semi-log fit is $1439.9 + 38.0\ln C$ with $R^2 = 0.9754$ and RMSE of 7.47 Elo. The simulations average 8.5 Pareto configurations and 19.6 Elo RMSE.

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

![Subscription Tier Sensitivity (≥1192.2 Elo): Top 10 Models across $20, $100, and $200 tiers](outputs/subscription_tier_comparison.png)

| Tier | Mean weights (semi-log / Box-Cox / shifted log) | Mean RMSE | First by MI Elo vs. frontier (±1 SD) | Second | Third |
| --- | --- | ---: | --- | --- | --- |
| **`$20/mo`** | 89.0% / 5.5% / 5.5% | 28.7 | **Claude Opus 5.5 (max)** +39.3 ± 12.8 | Claude Opus 5.5 (xhigh) +25.5 | Gemini 4 Neon (xhigh) +18.5 |
| **`$100/mo`** | 95.0% / 2.5% / 2.5% | 19.6 | **GPT-6.3 Astra (xhigh)** +13.2 ± 22.1 | GPT-6.3 Astra (high) +9.7 | Claude Fable 5.2 (medium) +4.2 |
| **`$200/mo`** | 91.8% / 4.1% / 4.1% | 21.1 | **GPT-6.3 Astra (xhigh)** +11.7 ± 25.4 | Gemini 4 Neon (high) +9.2 | GPT-6.3 Astra (high) +8.4 |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 12 | -53.6 | **-32.3** | -17.8 | +4.2 |
| **OpenAI** | 11 | -50.7 | **-51.1** | -79.5 | +13.2 |
| **Google** | 9 | -37.2 | **-60.8** | -65.7 | -19.3 |

---

## Full Subscription-Adjusted Ranking (All 32 Active Configurations ≥1192.2 Elo, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 3-provider API Rubin MI ranking to the `$100/mo` subscription Rubin MI ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 32 active frontier-class (≥20% win rate / ≥1192.2 Elo) configurations ranked relative to the Rubin MI Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | +9 | **GPT-6.3 Astra** | xhigh | $2.02 | 52.8x | $0.0382 | 1327.1 | 1314.2 | **+13.2** | [-31.9, +54.0] | 72.9% | Interp |
| 2 | +4 | **GPT-6.3 Astra** | high | $1.47 | 52.8x | $0.0279 | 1310.6 | 1300.8 | **+9.7** | [-26.9, +49.7] | 91.3% | Interp |
| 3 | -2 | **Claude Fable 5.2** | medium | $1.84 | 12.3x | $0.1498 | 1377.6 | 1374.1 | **+4.2** | [-39.6, +39.2] | 60.6% | Extrap |
| 4 | -2 | **Claude Fable 5.2** | low | $1.53 | 12.3x | $0.1242 | 1363.8 | 1366.4 | **-1.6** | [-49.8, +42.6] | 60.4% | Extrap |
| 5 | 0 | **GPT-6.3 Astra** | medium | $0.80 | 52.8x | $0.0152 | 1270 | 1273.8 | **-3.8** | [-34.0, +29.0] | 98.1% | Obs |
| 6 | +17 | **GPT-6.3 Astra** | max | $4.25 | 52.8x | $0.0805 | 1340 | 1347.3 | **-7.3** | [-38.2, +12.9] | 48.4% | Obs |
| 7 | +22 | **Claude Opus 5.5** | max | $7.91 | 57.3x | $0.1380 | 1361 | 1371.0 | **-10.0** | [-46.1, +9.2] | 41.7% | Obs |
| 8 | -5 | **Claude Fable 5.2** | high | $4.10 | 12.3x | $0.3335 | 1396.9 | 1410.0 | **-12.5** | [-56.0, +17.4] | 68.6% | Extrap |
| 9 | -1 | **Claude Fable 5.2** | xhigh | $6.44 | 12.3x | $0.5234 | 1414.3 | 1429.3 | **-14.5** | [-63.7, +13.1] | 74.6% | Extrap |
| 10 | +15 | **Claude Opus 5.5** | xhigh | $4.52 | 57.3x | $0.0789 | 1331.7 | 1346.3 | **-15.2** | [-62.7, +30.9] | 34.9% | Interp |
| 11 | -4 | **Gemini 4 Neon** | high | $1.55 | 26.1x | $0.0593 | 1314.3 | 1333.6 | **-19.3** | [-70.7, +26.0] | 28.8% | Extrap |
| 12 | +2 | **Claude Fable 5.2** | max | $10.99 | 12.3x | $0.8935 | 1433 | 1453.4 | **-20.4** | [-92.9, +13.7] | 73.9% | Obs |
| 13 | -1 | **Gemini 4 Neon** | xhigh | $2.55 | 26.1x | $0.0977 | 1331 | 1355.8 | **-24.8** | [-56.7, -5.4] | 0.0% | Obs |
| 14 | -10 | **Gemini 4 Neon** | medium | $0.83 | 26.1x | $0.0318 | 1278.9 | 1306.2 | **-28.4** | [-84.2, +16.6] | 25.0% | Extrap |
| 15 | +13 | **Claude Opus 5.5** | high | $2.44 | 57.3x | $0.0426 | 1281 | 1319.2 | **-38.2** | [-63.0, -14.4] | 0.9% | Obs |
| 16 | +11 | **Claude Opus 5.5** | medium | $1.78 | 57.3x | $0.0310 | 1258.3 | 1305.2 | **-46.7** | [-99.1, +4.0] | 10.6% | Extrap |
| 17 | +15 | **GPT-6.3 Astra** | persistent | $11.74 | 52.8x | $0.2224 | 1339.5 | 1392.5 | **-52.5** | [-116.4, -4.5] | 6.2% | Interp |
| 18 | -9 | **Gemini 4 Neon** | low | $0.41 | 26.1x | $0.0157 | 1210.6 | 1274.6 | **-63.5** | [-143.1, +0.2] | 46.6% | Extrap |
| 19 | +3 | **Gemini 4 Hydrogen** | xhigh | $1.51 | 26.1x | $0.0579 | 1267 | 1332.7 | **-65.7** | [-91.7, -44.0] | 0.0% | Obs |
| 20 | -2 | **Gemini 4 Hydrogen** | high | $0.93 | 26.1x | $0.0357 | 1244.7 | 1311.7 | **-66.6** | [-123.7, -14.3] | 1.3% | Extrap |
| 21 | +9 | **Claude Sonnet 5.5** | xhigh | $2.18 | 42.1x | $0.0518 | 1254.8 | 1327.9 | **-73.1** | [-122.6, -25.0] | 0.6% | Interp |
| 22 | +4 | **Claude Sonnet 5.5** | high | $1.00 | 42.1x | $0.0238 | 1218 | 1293.6 | **-75.6** | [-103.0, -46.5] | 0.0% | Obs |
| 23 | -12 | **GPT-6.1 Terra** | xhigh | $0.41 | 21.8x | $0.0190 | 1202.1 | 1283.8 | **-79.5** | [-130.4, -29.2] | 3.4% | Interp |
| 24 | +7 | **Claude Sonnet 5.5** | max | $4.69 | 42.1x | $0.1114 | 1277 | 1361.6 | **-84.6** | [-118.2, -65.0] | 0.0% | Obs |
| 25 | -8 | **GPT-6.1 Sol** | high | $0.65 | 21.8x | $0.0297 | 1218.1 | 1303.4 | **-84.9** | [-136.4, -37.4] | 0.0% | Interp |
| 26 | -5 | **GPT-6.1 Terra** | max | $0.97 | 21.8x | $0.0445 | 1236 | 1321.2 | **-85.2** | [-109.6, -61.5] | 0.0% | Obs |
| 27 | -8 | **GPT-6.1 Sol** | xhigh | $0.79 | 21.8x | $0.0362 | 1225.8 | 1312.3 | **-86.3** | [-136.9, -36.0] | 0.1% | Interp |
| 28 | -12 | **Gemini 4 Carbon** | high | $2.22 | 8.7x | $0.2552 | 1310 | 1398.1 | **-88.1** | [-134.3, -66.5] | 0.0% | Obs |
| 29 | -14 | **Gemini 4 Carbon** | medium | $1.91 | 8.7x | $0.2196 | 1302.9 | 1391.5 | **-88.9** | [-149.0, -38.7] | 0.0% | Extrap |
| 30 | -17 | **GPT-6.1 Sol** | medium | $0.44 | 21.8x | $0.0202 | 1197 | 1286.4 | **-89.4** | [-117.2, -59.0] | 0.0% | Obs |
| 31 | -7 | **GPT-6.1 Sol** | max | $1.18 | 21.8x | $0.0541 | 1234 | 1329.8 | **-95.8** | [-121.3, -73.9] | 0.0% | Obs |
| 32 | -12 | **Gemini 4 Carbon** | low | $2.07 | 8.7x | $0.2379 | 1294.6 | 1395.3 | **-101.6** | [-164.8, -49.1] | 0.0% | Extrap |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API MI workbook, Subscription MI workbook, all charts & docs/index.html
```
