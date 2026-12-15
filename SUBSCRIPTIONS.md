# Subscription-Adjusted Tokenomics (≥20% Win Rate Cohort): Per-Model Value Under SemiAnalysis Subsidies

A companion analysis to the [API-cost study](README.md) evaluating all **32 active frontier-class Anthropic, Google, and OpenAI model/effort configurations** meeting the dynamic **≥20% implied Elo win-rate threshold vs. the current #1 model** ($S \ge 1431 - 400\log_{10}(4) = 1190.2$ Elo, excluding superseded older generations `Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra`, and `GPT-6.2 Astra`; retaining `GPT-6.1 Sol` because it outscores `GPT-6.2 Sol`) under **SemiAnalysis's measured monthly API-value-to-price subsidy multiples** (*"Every Plan, Every Model"*, plus `GPT-6.3 Astra` at `3×` the `GPT-6.2 Astra` OpenAI subsidy) using full floating-point costs, the **50/50 AA Intelligence Index + AA-Briefcase Analytical Quality Elo** composite imputer, shared **$M = 1{,}000$ Student-$t$ Rubin Multiple Imputation draws**, and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, inspect 95% MI CIs & `P(Pareto)`, switch Score Imputers or Effort-Scaling Slope ($\beta$), or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost (≥1190 Elo / ≥20% Win Rate)](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the **`$100/month` power-user tier** (`Claude Max $100`, `Google AI Ultra 5x $100`, `ChatGPT Pro 100 $100`) and defining each model's **Effective Subscription Cost** (representing the 100% monthly cap-utilization lower bound) as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{Subscription Subsidy Multiple}}$$

each subscription tier is evaluated across the **exact same $M = 1{,}000$ correlated Student-$t$ Rubin MI draws** as [`analyze.py`](analyze.py) on the dynamic **≥20% win-rate cohort** (≥1190.2 Elo today).

On the `$100/mo` tier (averaging **6.8 Pareto configs** per draw, **8** on point estimates; mean frontier $\text{RMSE} = 31.6$ Elo, point $\text{RMSE} = 28.2$ Elo), **Semi-Log** ($1444.6 + 31.5\ln C$) carries **`99.0%`** mean MI Akaike weight (`Box-Cox` `0.5%`, `Shifted Log` `0.5%`).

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
| **`$20/mo`** | **Semi-Log `95.0%`** / Box-Cox `2.5%` / Shifted Log `2.5%` (`37.9` Elo) | `GPT-6.3 Astra` (`22.5×` via Plus Work/Codex) sweeps `#1–#3` (`xhigh` `+41.4`, `high` `+36.3`, `max` `+32.8`), ahead of `Claude Opus 5.5` (`58.9×`), while `Claude Fable 5.2` remains excluded (`1.0×`) | **`GPT-6.3 Astra (xhigh)`** (`+41.4 ± 23.9`) | `GPT-6.3 Astra (high)` (`+36.3 ± 22.1`), `GPT-6.3 Astra (max)` (`+32.8 ± 23.3`) |
| **`$100/mo`** | **Semi-Log `99.0%`** / Box-Cox `0.5%` / Shifted Log `0.5%` (`31.6` Elo) | `GPT-6.3 Astra` (`52.8×`) sweeps `#1–#4` (`xhigh` `+30.1`, `high` `+28.3`, `max` `+14.2`, `medium` `+13.9`), ahead of `Claude Fable 5.2 (medium)` (`-24.4`) | **`GPT-6.3 Astra (xhigh)`** (`+30.1 ± 22.2`) | `GPT-6.3 Astra (high)` (`+28.3 ± 20.2`), `GPT-6.3 Astra (max)` (`+14.2 ± 21.5`) |
| **`$200/mo`** | **Semi-Log `98.3%`** / Box-Cox `0.9%` / Shifted Log `0.9%` (`31.7` Elo) | `GPT-6.3 Astra` (`53.1×`) sweeps `#1–#4` (`+15.3` to `+31.7`), ahead of `Claude Fable 5.2 (medium)` (`-23.9`) | **`GPT-6.3 Astra (xhigh)`** (`+31.7 ± 22.7`) | `GPT-6.3 Astra (high)` (`+30.1 ± 20.7`), `GPT-6.3 Astra (medium)` (`+16.1 ± 17.2`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 12 | -64.5 | **-57.4** | -32.9 | -24.4 |
| **OpenAI** | 12 | -45.5 | **-58.9** | -82.4 | +30.1 |
| **Google** | 8 | -66.4 | **-95.9** | -100.1 | -62.6 |

---

## Full Subscription-Adjusted Ranking (All 32 Active Configurations ≥1190.2 Elo, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 3-provider API Rubin MI ranking to the `$100/mo` subscription Rubin MI ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 32 active frontier-class (≥20% win rate / ≥1190.2 Elo) configurations ranked relative to the Rubin MI Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | +4 | **GPT-6.3 Astra** | xhigh | $1.92 | 52.8x | $0.0364 | 1371.7 | 1344.0 | **+30.1** | [-13.9, +71.7] | 70.7% | Extrap |
| 2 | 0 | **GPT-6.3 Astra** | high | $1.41 | 52.8x | $0.0267 | 1359.7 | 1332.0 | **+28.3** | [-10.5, +67.4] | 89.7% | Extrap |
| 3 | +4 | **GPT-6.3 Astra** | max | $4.00 | 52.8x | $0.0758 | 1385 | 1370.8 | **+14.2** | [-34.1, +51.6] | 61.3% | Obs |
| 4 | -3 | **GPT-6.3 Astra** | medium | $0.78 | 52.8x | $0.0147 | 1323.8 | 1309.7 | **+13.9** | [-18.4, +46.2] | 99.3% | Extrap |
| 5 | -2 | **Claude Fable 5.2** | medium | $1.88 | 12.3x | $0.1525 | 1372.8 | 1396.5 | **-24.4** | [-85.8, +20.3] | 22.0% | Extrap |
| 6 | +19 | **GPT-6.3 Astra** | persistent | $10.94 | 52.8x | $0.2072 | 1382.8 | 1408.8 | **-25.4** | [-90.1, +13.2] | 32.4% | Extrap |
| 7 | +10 | **Claude Opus 5.5** | xhigh | $4.47 | 57.3x | $0.0781 | 1344.2 | 1371.9 | **-26.9** | [-90.2, +29.0] | 7.0% | Interp |
| 8 | -2 | **Claude Fable 5.2** | high | $4.14 | 12.3x | $0.3368 | 1398.0 | 1426.4 | **-29.5** | [-86.6, +6.0] | 45.0% | Extrap |
| 9 | -5 | **Claude Fable 5.2** | low | $1.56 | 12.3x | $0.1267 | 1358.7 | 1389.7 | **-30.9** | [-95.3, +15.0] | 12.6% | Extrap |
| 10 | +16 | **Claude Opus 5.5** | max | $7.93 | 57.3x | $0.1384 | 1361 | 1393.5 | **-32.5** | [-77.4, -4.0] | 0.0% | Obs |
| 11 | -1 | **Claude Fable 5.2** | max | $10.99 | 12.3x | $0.8935 | 1431 | 1463.8 | **-32.8** | [-97.1, -1.5] | 73.4% | Obs |
| 12 | -3 | **Claude Fable 5.2** | xhigh | $6.47 | 12.3x | $0.5263 | 1409.5 | 1443.0 | **-33.1** | [-96.4, +2.1] | 52.1% | Extrap |
| 13 | -5 | **GPT-6.3 Astra** | low | $0.33 | 52.8x | $0.0062 | 1225.9 | 1276.8 | **-51.0** | [-93.7, -4.9] | 100.0% | Extrap |
| 14 | -1 | **Gemini 4 Neon** | xhigh | $2.56 | 26.1x | $0.0981 | 1318 | 1380.6 | **-62.6** | [-110.1, -29.5] | 0.0% | Obs |
| 15 | +12 | **Claude Opus 5.5** | high | $2.38 | 57.3x | $0.0415 | 1283 | 1348.2 | **-65.2** | [-116.5, -20.6] | 0.1% | Obs |
| 16 | -5 | **Gemini 4 Neon** | high | $1.56 | 26.1x | $0.0598 | 1296.4 | 1362.0 | **-65.3** | [-127.8, -6.4] | 0.5% | Extrap |
| 17 | +12 | **Claude Opus 5.5** | medium | $1.74 | 57.3x | $0.0303 | 1255.9 | 1336.3 | **-81.4** | [-149.1, -20.1] | 1.1% | Extrap |
| 18 | -6 | **Gemini 4 Neon** | medium | $0.84 | 26.1x | $0.0323 | 1256.1 | 1338.9 | **-83.1** | [-139.4, -23.5] | 0.6% | Extrap |
| 19 | +2 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 26.1x | $0.0582 | 1266 | 1360.9 | **-94.9** | [-142.6, -53.9] | 0.0% | Obs |
| 20 | 0 | **Gemini 4 Hydrogen** | high | $0.94 | 26.1x | $0.0361 | 1238.2 | 1343.0 | **-105.2** | [-164.6, -44.5] | 0.4% | Extrap |
| 21 | +10 | **Claude Sonnet 5.5** | xhigh | $2.24 | 42.1x | $0.0533 | 1251.7 | 1357.7 | **-105.4** | [-165.1, -47.0] | 0.0% | Interp |
| 22 | -8 | **Gemini 4 Carbon** | high | $2.23 | 8.7x | $0.2563 | 1309 | 1416.7 | **-107.7** | [-156.7, -83.1] | 0.0% | Obs |
| 23 | +9 | **Claude Sonnet 5.5** | max | $4.91 | 42.1x | $0.1166 | 1276 | 1387.1 | **-111.1** | [-157.4, -80.5] | 0.0% | Obs |
| 24 | -8 | **Gemini 4 Carbon** | medium | $1.92 | 8.7x | $0.2209 | 1297.7 | 1411.1 | **-112.7** | [-183.8, -51.4] | 0.0% | Extrap |
| 25 | -3 | **GPT-6.1 Terra** | max | $0.97 | 21.8x | $0.0445 | 1237 | 1350.8 | **-113.8** | [-164.4, -70.2] | 0.0% | Obs |
| 26 | +4 | **Claude Sonnet 5.5** | high | $1.01 | 42.1x | $0.0240 | 1212 | 1327.5 | **-115.5** | [-173.0, -62.2] | 0.3% | Obs |
| 27 | -12 | **GPT-6.1 Terra** | xhigh | $0.43 | 21.8x | $0.0195 | 1202.7 | 1319.9 | **-116.9** | [-188.6, -44.7] | 5.4% | Interp |
| 28 | -5 | **GPT-6.1 Sol** | xhigh | $0.80 | 21.8x | $0.0365 | 1223.9 | 1343.2 | **-119.4** | [-182.4, -56.9] | 0.0% | Interp |
| 29 | -10 | **GPT-6.1 Sol** | high | $0.66 | 21.8x | $0.0303 | 1216.2 | 1336.6 | **-120.8** | [-191.9, -55.4] | 0.2% | Interp |
| 30 | -2 | **GPT-6.1 Sol** | max | $1.16 | 21.8x | $0.0532 | 1236 | 1357.5 | **-121.5** | [-170.2, -80.0] | 0.0% | Obs |
| 31 | -13 | **GPT-6.1 Sol** | medium | $0.46 | 21.8x | $0.0211 | 1198 | 1322.7 | **-124.7** | [-183.6, -69.1] | 1.2% | Obs |
| 32 | -8 | **Gemini 4 Carbon** | low | $2.08 | 8.7x | $0.2391 | 1277.7 | 1413.9 | **-135.3** | [-203.7, -74.7] | 0.0% | Extrap |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API MI workbook, Subscription MI workbook, all charts & docs/index.html
```
